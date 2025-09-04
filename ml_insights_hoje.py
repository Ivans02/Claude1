#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Análise dos dados coletados hoje para melhorar ML de amanhã
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime
import os
from collections import Counter

class MLInsightsHoje:
    """Analisa os dados de hoje para otimizar ML de amanhã"""
    
    def __init__(self):
        self.dados_hoje = {}
        self.insights = {}
        
    def carregar_dados_hoje(self):
        """Carrega todos os dados coletados hoje (03/09/2025)"""
        print("CARREGANDO DADOS DE HOJE (03/09/2025)")
        print("="*60)
        
        # Buscar datasets ML existentes
        datasets_ml = [f for f in os.listdir('.') if f.startswith('ml_dataset_20250903') and f.endswith('.csv')]
        
        print(f"Datasets ML encontrados: {len(datasets_ml)}")
        for dataset in datasets_ml:
            size = os.path.getsize(dataset) / 1024  # KB
            print(f"  {dataset} ({size:.1f}KB)")
        
        # Carregar o dataset mais completo
        if datasets_ml:
            dataset_principal = sorted(datasets_ml, key=lambda x: os.path.getsize(x))[-1]
            
            try:
                df_ml = pd.read_csv(dataset_principal)
                self.dados_hoje['ml_dataset'] = df_ml
                print(f"\nDataset principal: {dataset_principal}")
                print(f"  Amostras: {len(df_ml):,}")
                print(f"  Features: {len(df_ml.columns)}")
                print(f"  Período: {df_ml['timestamp'].iloc[0]} até {df_ml['timestamp'].iloc[-1]}")
            except Exception as e:
                print(f"Erro ao carregar {dataset_principal}: {e}")
        
        # Carregar dados de trades das sessões principais
        trade_files = [
            'data/trades/trades_20250903_102252.csv',
            'data/trades/trades_20250903_153126.csv'
        ]
        
        total_trades = 0
        for trade_file in trade_files:
            if os.path.exists(trade_file):
                try:
                    df_trades = pd.read_csv(trade_file)
                    total_trades += len(df_trades)
                    session_id = trade_file.split('_')[1] + '_' + trade_file.split('_')[2].replace('.csv', '')
                    self.dados_hoje[f'trades_{session_id}'] = df_trades
                    print(f"\nTrades {session_id}: {len(df_trades):,} registros")
                except Exception as e:
                    print(f"Erro ao carregar {trade_file}: {e}")
        
        print(f"\nTotal de trades hoje: {total_trades:,}")
        
        # Carregar dados de regimes
        regime_files = [f for f in os.listdir('data/regimes') if '20250903' in f and os.path.getsize(f'data/regimes/{f}') > 100]
        
        total_regimes = 0
        for regime_file in regime_files[:3]:  # Top 3 arquivos por tamanho
            try:
                with open(f'data/regimes/{regime_file}', 'r', encoding='utf-8') as f:
                    regimes = json.load(f)
                total_regimes += len(regimes)
                session_id = regime_file.replace('regimes_', '').replace('.json', '')
                self.dados_hoje[f'regimes_{session_id}'] = regimes
            except Exception as e:
                print(f"Erro ao carregar {regime_file}: {e}")
        
        print(f"Análises de regime: {total_regimes:,} registros")
        
        return True
    
    def analisar_padroes_descobertos(self):
        """Analisa padrões descobertos hoje que podem ser úteis amanhã"""
        print(f"\nPADROES DESCOBERTOS HOJE")
        print("="*60)
        
        if 'ml_dataset' not in self.dados_hoje:
            print("Dataset ML não disponível")
            return
            
        df = self.dados_hoje['ml_dataset']
        
        # 1. Padrões de Regime
        print("1. PADROES DE REGIME:")
        regimes = df['regime'].value_counts()
        for regime, count in regimes.items():
            pct = (count / len(df)) * 100
            confianca_media = df[df['regime'] == regime]['regime_confianca'].mean()
            print(f"   {regime}: {count} ocorrencias ({pct:.1f}%) - Conf. media: {confianca_media:.1f}%")
        
        # 2. Padrões de Temperatura
        print(f"\n2. PADROES DE TEMPERATURA:")
        temp_stats = df['temperatura'].describe()
        print(f"   Media: {temp_stats['mean']:.1f}°")
        print(f"   Min/Max: {temp_stats['min']:.1f}° / {temp_stats['max']:.1f}°")
        print(f"   Desvio padrao: {temp_stats['std']:.1f}°")
        
        # Classificações de temperatura mais frequentes
        temp_class = df['temp_classificacao'].value_counts()
        print(f"   Classificacoes mais frequentes:")
        for classe, count in temp_class.head().items():
            pct = (count / len(df)) * 100
            print(f"     {classe}: {pct:.1f}%")
        
        # 3. Padrões de Fluxo
        print(f"\n3. PADROES DE FLUXO:")
        fluxo_dominio = df['fluxo_dominio'].value_counts()
        for dominio, count in fluxo_dominio.items():
            pct = (count / len(df)) * 100
            print(f"   {dominio}: {pct:.1f}%")
        
        # Fluxo institucional médio
        fluxo_inst_medio = df['fluxo_institucional_pct'].mean()
        print(f"   Fluxo institucional medio: {fluxo_inst_medio:.1f}%")
        
        # 4. Correlações importantes
        print(f"\n4. CORRELACOES IMPORTANTES:")
        correlations = df[['temperatura', 'regime_confianca', 'fluxo_institucional_pct', 'volume_total']].corr()
        print(f"   Temperatura x Confianca Regime: {correlations.loc['temperatura', 'regime_confianca']:.3f}")
        print(f"   Temperatura x Fluxo Institucional: {correlations.loc['temperatura', 'fluxo_institucional_pct']:.3f}")
        print(f"   Volume x Temperatura: {correlations.loc['volume_total', 'temperatura']:.3f}")
        
        # 5. Momentos de alta atividade
        print(f"\n5. MOMENTOS DE ALTA ATIVIDADE:")
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hora'] = df['timestamp'].dt.hour
        atividade_por_hora = df.groupby('hora')['temperatura'].mean().sort_values(ascending=False)
        
        print("   Horarios mais ativos (por temperatura media):")
        for hora, temp_media in atividade_por_hora.head().items():
            print(f"     {hora:02d}h: {temp_media:.1f}° media")
        
        return True
    
    def gerar_insights_para_amanha(self):
        """Gera insights específicos para melhorar trading de amanhã"""
        print(f"\nINSIGHTS PARA AMANHA (04/09/2025)")
        print("="*60)
        
        if 'ml_dataset' not in self.dados_hoje:
            print("Dataset ML não disponível")
            return
        
        df = self.dados_hoje['ml_dataset']
        insights = []
        
        # 1. Horários ótimos para trading
        print("1. HORARIOS OTIMOS PARA TRADING:")
        df['hora'] = pd.to_datetime(df['timestamp']).dt.hour
        
        # Encontrar horários com maior volume e temperatura
        horarios_quentes = df[df['temperatura'] > df['temperatura'].quantile(0.75)]
        melhores_horarios = horarios_quentes['hora'].value_counts().head()
        
        for hora, freq in melhores_horarios.items():
            temp_media = df[df['hora'] == hora]['temperatura'].mean()
            volume_medio = df[df['hora'] == hora]['volume_total'].mean() / 1e6  # Milhões
            print(f"   {hora:02d}h: {freq} eventos quentes, Temp={temp_media:.1f}°, Vol=R${volume_medio:.0f}M")
            insights.append(f"Horario {hora:02d}h e otimo: temperatura media {temp_media:.1f}° e volume {volume_medio:.0f}M")
        
        # 2. Configurações de regime mais confiáveis
        print(f"\n2. CONFIGURACOES DE REGIME MAIS CONFIAVEIS:")
        regimes_confiaveis = df[df['regime_confianca'] > 70]
        if len(regimes_confiaveis) > 0:
            regime_stats = regimes_confiaveis.groupby('regime').agg({
                'regime_confianca': 'mean',
                'temperatura': 'mean',
                'fluxo_institucional_pct': 'mean'
            }).sort_values('regime_confianca', ascending=False)
            
            for regime, stats in regime_stats.iterrows():
                print(f"   {regime}: Conf={stats['regime_confianca']:.1f}%, "
                      f"Temp={stats['temperatura']:.1f}°, FluxoInst={stats['fluxo_institucional_pct']:.1f}%")
                insights.append(f"Regime {regime} confiavel quando confianca > 70%, temperatura ~{stats['temperatura']:.1f}°")
        
        # 3. Thresholds ótimos descobertos
        print(f"\n3. THRESHOLDS OTIMOS DESCOBERTOS:")
        
        # Temperatura para entrada
        temp_q75 = df['temperatura'].quantile(0.75)
        temp_q90 = df['temperatura'].quantile(0.90)
        print(f"   Temperatura minima para entrada: {temp_q75:.1f}° (Q75) ou {temp_q90:.1f}° (Q90 - mais conservador)")
        insights.append(f"Usar temperatura > {temp_q75:.1f}° para sinais de entrada")
        
        # Fluxo institucional dominante
        fluxo_inst_dominante = df[df['fluxo_dominio'] == 'institucional']['fluxo_institucional_pct'].mean()
        print(f"   Fluxo institucional para dominio: {fluxo_inst_dominante:.1f}%")
        insights.append(f"Fluxo institucional > {fluxo_inst_dominante:.1f}% indica dominio institucional")
        
        # 4. Padrões de volatilidade
        print(f"\n4. PADROES DE VOLATILIDADE:")
        if 'temp_delta' in df.columns:
            volatilidade_alta = df[abs(df['temp_delta']) > 5]  # Mudança de temperatura > 5°
            if len(volatilidade_alta) > 0:
                print(f"   {len(volatilidade_alta)} momentos de alta volatilidade detectados")
                vol_stats = volatilidade_alta[['temperatura', 'regime_confianca', 'volume_total']].mean()
                print(f"   Durante volatilidade: Temp={vol_stats['temperatura']:.1f}°, "
                      f"Conf={vol_stats['regime_confianca']:.1f}%, Vol=R${vol_stats['volume_total']/1e6:.0f}M")
                insights.append(f"Alta volatilidade quando mudanca temperatura > 5°")
        
        # 5. Smart Money patterns (se disponível)
        print(f"\n5. SMART MONEY PATTERNS:")
        # Analisar dados de trades institucionais das sessões principais
        trades_institucionais = []
        for key, df_trades in self.dados_hoje.items():
            if 'trades_' in key and isinstance(df_trades, pd.DataFrame):
                inst_trades = df_trades[df_trades['buy_categoria'] == 'institucional']
                if len(inst_trades) > 0:
                    volume_inst = inst_trades['volume'].sum()
                    trades_institucionais.append(volume_inst)
        
        if trades_institucionais:
            volume_inst_total = sum(trades_institucionais) / 1e6  # Milhões
            print(f"   Volume institucional total hoje: R$ {volume_inst_total:.0f}M")
            insights.append(f"Volume institucional significativo: R$ {volume_inst_total:.0f}M detectado hoje")
        
        # Salvar insights para arquivo
        self.insights = {
            'data_analise': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'dados_fonte': f"Sessoes de {datetime.now().strftime('%d/%m/%Y')}",
            'total_amostras_ml': len(df),
            'insights': insights,
            'thresholds_recomendados': {
                'temperatura_minima': float(temp_q75),
                'temperatura_conservadora': float(temp_q90),
                'fluxo_institucional_dominante': float(fluxo_inst_dominante) if 'fluxo_inst_dominante' in locals() else None
            },
            'horarios_otimos': list(melhores_horarios.index[:3]),
            'regimes_mais_confiaveis': list(regime_stats.index[:2]) if 'regime_stats' in locals() else []
        }
        
        return insights
    
    def salvar_configuracao_amanha(self):
        """Salva configuração otimizada para usar amanhã"""
        print(f"\n6. SALVANDO CONFIGURACAO PARA AMANHA:")
        
        config_amanha = {
            'data_criacao': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'baseado_em': 'Dados coletados em 03/09/2025',
            
            'parametros_otimizados': {
                'temperatura_minima_entrada': self.insights.get('thresholds_recomendados', {}).get('temperatura_minima', 15.0),
                'confianca_regime_minima': 70,
                'fluxo_institucional_dominante': self.insights.get('thresholds_recomendados', {}).get('fluxo_institucional_dominante', 50.0),
                'horarios_preferenciais': self.insights.get('horarios_otimos', [10, 11, 14]),
                'regimes_confiaveis': self.insights.get('regimes_mais_confiaveis', ['alta_volatilidade'])
            },
            
            'estrategias_sugeridas': [
                'Aguardar temperatura > {}° para entradas'.format(self.insights.get('thresholds_recomendados', {}).get('temperatura_minima', 15.0)),
                'Priorizar horários: {}'.format(', '.join([f'{h}h' for h in self.insights.get('horarios_otimos', [10, 11, 14])])),
                'Focar em regimes com confiança > 70%',
                'Monitorar fluxo institucional para timing',
                'Usar dados históricos para refinar thresholds'
            ],
            
            'features_importantes': [
                'temperatura',
                'regime_confianca', 
                'fluxo_institucional_pct',
                'temp_delta',
                'volume_delta',
                'hora_do_dia'
            ]
        }
        
        # Salvar configuração
        with open('config_ml_amanha.json', 'w', encoding='utf-8') as f:
            json.dump(config_amanha, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"Configuracao salva em: config_ml_amanha.json")
        
        return config_amanha

def main():
    """Executa análise completa dos dados de hoje"""
    
    print("ANALISE ML - DADOS DE HOJE PARA OTIMIZAR AMANHA")
    print("="*80)
    
    analyzer = MLInsightsHoje()
    
    # Carregar dados
    if not analyzer.carregar_dados_hoje():
        print("Falha ao carregar dados")
        return
    
    # Analisar padrões
    analyzer.analisar_padroes_descobertos()
    
    # Gerar insights
    insights = analyzer.gerar_insights_para_amanha()
    
    # Salvar configuração
    config = analyzer.salvar_configuracao_amanha()
    
    print(f"\n" + "="*80)
    print("RESUMO PARA AMANHA")
    print("="*80)
    print("Os seguintes dados foram coletados hoje e podem ser usados amanha:")
    print(f"1. {len(analyzer.dados_hoje.get('ml_dataset', []))} amostras de ML com 16+ features")
    print(f"2. Padroes de regime, temperatura e fluxo mapeados")
    print(f"3. Horarios otimos identificados: {config['parametros_otimizados']['horarios_preferenciais']}")
    print(f"4. Thresholds calibrados baseados em dados reais")
    print(f"5. Configuracao salva em: config_ml_amanha.json")
    print(f"\nUSE: python monitor.py --config config_ml_amanha.json (se implementado)")

if __name__ == "__main__":
    main()