#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Market Insights - Análise Específica do WINV25
Insights estratégicos baseados nos padrões descobertos
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
import argparse
from datetime import datetime, timedelta
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')

class MarketInsights:
    """Gerador de insights estratégicos do mercado WINV25"""
    
    def __init__(self, data_dir="./data"):
        """
        Inicializa o gerador de insights
        
        Args:
            data_dir: Diretório com os dados coletados
        """
        self.data_dir = Path(data_dir)
        self.sessions = self._discover_sessions()
        
    def _discover_sessions(self):
        """Descobre sessões disponíveis"""
        sessions = {}
        trades_dir = self.data_dir / "trades"
        if trades_dir.exists():
            for file in trades_dir.glob("trades_*.csv"):
                session_id = file.stem.replace("trades_", "")
                sessions[session_id] = {'trades': file}
                
                # Adicionar outros arquivos
                for subdir in ['regimes', 'temperature', 'snapshots']:
                    json_file = self.data_dir / subdir / f"{subdir}_{session_id}.json"
                    if json_file.exists():
                        sessions[session_id][subdir] = json_file
        
        return sessions
    
    def load_session_data(self, session_id):
        """Carrega dados de uma sessão"""
        if session_id not in self.sessions:
            raise ValueError(f"Sessão {session_id} não encontrada")
        
        session_data = {}
        files = self.sessions[session_id]
        
        # Carregar trades
        if 'trades' in files:
            df_trades = pd.read_csv(files['trades'])
            df_trades['timestamp'] = pd.to_datetime(df_trades['timestamp'], format='mixed')
            session_data['trades'] = df_trades
        
        # Carregar dados JSON
        for data_type in ['regimes', 'temperature', 'snapshots']:
            if data_type in files:
                with open(files[data_type], 'r', encoding='utf-8') as f:
                    session_data[data_type] = json.load(f)
        
        return session_data
    
    def generate_trading_insights(self, session_id):
        """
        Gera insights estratégicos para trading
        
        Args:
            session_id: ID da sessão para analisar
        """
        print(f"💡 INSIGHTS ESTRATÉGICOS - SESSÃO: {session_id}")
        print("="*80)
        
        data = self.load_session_data(session_id)
        
        # 1. Insights de Timing
        self._timing_insights(data, session_id)
        
        # 2. Insights de Corretoras Chave
        self._key_brokers_insights(data, session_id)
        
        # 3. Insights de Regime Trading
        self._regime_trading_insights(data, session_id)
        
        # 4. Insights de Temperatura
        self._temperature_insights(data, session_id)
        
        # 5. Insights de Fluxo Institucional
        self._institutional_flow_insights(data, session_id)
        
        # 6. Oportunidades Identificadas
        self._identify_opportunities(data, session_id)
        
        # 7. Recomendações Estratégicas
        self._strategic_recommendations(data, session_id)
    
    def _timing_insights(self, data, session_id):
        """Insights sobre timing e horários"""
        print("\n⏰ INSIGHTS DE TIMING")
        print("-" * 50)
        
        if 'trades' not in data:
            print("❌ Dados insuficientes")
            return
        
        df_trades = data['trades'].copy()
        df_trades['hora'] = df_trades['timestamp'].dt.hour
        df_trades['minuto'] = df_trades['timestamp'].dt.minute
        
        # Horário de maior atividade
        hourly_volume = df_trades.groupby('hora')['volume'].sum()
        hora_pico = hourly_volume.idxmax()
        vol_pico = hourly_volume.max()
        vol_total = hourly_volume.sum()
        pct_pico = (vol_pico / vol_total) * 100
        
        print(f"🎯 HORÁRIO DE OURO: {hora_pico:02d}:00")
        print(f"   Volume: R$ {vol_pico:,.0f} ({pct_pico:.1f}% do total)")
        print(f"   💡 Estratégia: Concentrar operações neste horário")
        
        # Distribuição por intervalos de 15 minutos
        df_trades['intervalo_15min'] = (df_trades['minuto'] // 15) * 15
        interval_stats = df_trades.groupby(['hora', 'intervalo_15min']).agg({
            'volume': 'sum',
            'price': ['mean', 'std']
        }).round(2)
        
        # Encontrar melhor janela de 15 minutos
        interval_volumes = df_trades.groupby(['hora', 'intervalo_15min'])['volume'].sum()
        if not interval_volumes.empty:
            best_interval = interval_volumes.idxmax()
            best_vol = interval_volumes.max()
            
            print(f"🕐 MELHOR JANELA: {best_interval[0]:02d}:{best_interval[1]:02d}-{best_interval[0]:02d}:{best_interval[1]+14:02d}")
            print(f"   Volume: R$ {best_vol:,.0f}")
            print(f"   💡 Estratégia: Janela de máxima liquidez")
        
        # Análise de volatilidade por horário
        hourly_volatility = df_trades.groupby('hora')['price'].std()
        if not hourly_volatility.empty:
            hora_mais_volatil = hourly_volatility.idxmax()
            vol_maxima = hourly_volatility.max()
            
            print(f"⚡ HORÁRIO MAIS VOLÁTIL: {hora_mais_volatil:02d}:00")
            print(f"   Volatilidade: ±{vol_maxima:.3f}")
            print(f"   💡 Estratégia: Ideal para scalping, cuidado com stops")
        
        # Padrão de concentração
        num_horas_ativas = len(hourly_volume[hourly_volume > 0])
        if num_horas_ativas <= 3:
            print(f"\n🎯 PADRÃO CONCENTRADO:")
            print(f"   Ativo apenas {num_horas_ativas} horas")
            print(f"   💡 Estratégia: Mercado muito focado - máxima atenção nos horários ativos")
        
    def _key_brokers_insights(self, data, session_id):
        """Insights sobre corretoras chave"""
        print("\n🏢 INSIGHTS DE CORRETORAS CHAVE")
        print("-" * 50)
        
        if 'trades' not in data:
            print("❌ Dados insuficientes")
            return
        
        df_trades = data['trades'].copy()
        
        # Consolidar atividade por corretora
        broker_activity = defaultdict(lambda: {
            'volume_total': 0, 'trades': 0, 'nome': '', 'categoria': '',
            'peso': 0, 'volume_compra': 0, 'volume_venda': 0, 'precos': []
        })
        
        for _, row in df_trades.iterrows():
            for side, agent_col, cat_col, peso_col, nome_col in [
                ('buy', 'buy_agent', 'buy_categoria', 'buy_peso', 'buy_nome'),
                ('sell', 'sell_agent', 'sell_categoria', 'sell_peso', 'sell_nome')
            ]:
                agent_id = row[agent_col]
                if agent_id == 0:
                    continue
                
                broker = broker_activity[agent_id]
                broker['nome'] = row[nome_col]
                broker['categoria'] = row[cat_col]
                broker['peso'] = row[peso_col]
                broker['volume_total'] += row['volume'] / 2
                broker['trades'] += 0.5
                broker['precos'].append(row['price'])
                
                if side == 'buy':
                    broker['volume_compra'] += row['volume'] / 2
                else:
                    broker['volume_venda'] += row['volume'] / 2
        
        # Converter para lista
        brokers_list = []
        for agent_id, stats in broker_activity.items():
            if stats['volume_total'] > 0:
                brokers_list.append({
                    'agent_id': agent_id,
                    'nome': stats['nome'],
                    'categoria': stats['categoria'],
                    'peso': stats['peso'],
                    'volume_total': stats['volume_total'],
                    'trades': int(stats['trades']),
                    'volume_medio': stats['volume_total'] / stats['trades'] if stats['trades'] > 0 else 0,
                    'bias_cv': (stats['volume_compra'] - stats['volume_venda']) / stats['volume_total'] if stats['volume_total'] > 0 else 0,
                    'preco_medio': np.mean(stats['precos']) if stats['precos'] else 0
                })
        
        df_brokers = pd.DataFrame(brokers_list)
        if df_brokers.empty:
            print("❌ Nenhuma atividade detectada")
            return
        
        # Identificar "market movers"
        total_volume = df_brokers['volume_total'].sum()
        market_movers = df_brokers[df_brokers['volume_total'] > total_volume * 0.05]  # >5% do volume
        
        print(f"🎯 MARKET MOVERS (>5% do volume):")
        for _, broker in market_movers.nlargest(5, 'volume_total').iterrows():
            pct_volume = (broker['volume_total'] / total_volume) * 100
            categoria_emoji = {'institucional': '🏦', 'varejo': '🏪', 'outros': '🏢'}.get(broker['categoria'], '❓')
            
            print(f"   {categoria_emoji} {broker['nome']} ({pct_volume:.1f}%)")
            print(f"      Volume: R$ {broker['volume_total']:,.0f} | Peso: {broker['peso']}")
            
            # Estratégia baseada no bias
            if abs(broker['bias_cv']) > 0.3:
                direction = "COMPRANDO" if broker['bias_cv'] > 0 else "VENDENDO"
                print(f"      📊 Status: {direction} (bias: {broker['bias_cv']:+.2f})")
                print(f"      💡 Estratégia: Seguir direção desta corretora")
        
        # Institucional vs Varejo
        inst_vol = df_brokers[df_brokers['categoria'] == 'institucional']['volume_total'].sum()
        varejo_vol = df_brokers[df_brokers['categoria'] == 'varejo']['volume_total'].sum()
        
        inst_pct = (inst_vol / total_volume) * 100
        varejo_pct = (varejo_vol / total_volume) * 100
        
        print(f"\n🏦 vs 🏪 INSTITUCIONAL vs VAREJO:")
        print(f"   Institucional: {inst_pct:.1f}% | Varejo: {varejo_pct:.1f}%")
        
        if inst_pct > 60:
            print(f"   💡 Estratégia: FORTE domínio institucional - seguir a direção")
        elif varejo_pct > 30:
            print(f"   💡 Estratégia: Varejo ativo - possível reversão")
        else:
            print(f"   💡 Estratégia: Fluxo equilibrado - aguardar definição")
    
    def _regime_trading_insights(self, data, session_id):
        """Insights para trading baseado em regimes"""
        print("\n📈 INSIGHTS DE REGIME TRADING")
        print("-" * 50)
        
        if 'regimes' not in data:
            print("❌ Dados de regime não disponíveis")
            return
        
        regimes = [r['regime'] for r in data['regimes']]
        confidences = [r['confianca'] for r in data['regimes']]
        
        if len(regimes) < 2:
            print("❌ Dados insuficientes")
            return
        
        # Regime dominante
        regime_counts = Counter(regimes)
        regime_dominante = regime_counts.most_common(1)[0]
        
        regime_emojis = {
            'trending_bull': '🐂',
            'trending_bear': '🐻',
            'sideways': '↔️',
            'alta_volatilidade': '⚡'
        }
        
        print(f"👑 REGIME DOMINANTE: {regime_emojis.get(regime_dominante[0], '❓')} {regime_dominante[0]}")
        print(f"   Duração: {regime_dominante[1]} períodos ({(regime_dominante[1]/len(regimes)*100):.1f}%)")
        
        # Estratégias por regime
        regime_strategies = {
            'trending_bull': {
                'estrategia': 'COMPRAR dips, EVITAR vendas',
                'setup': 'Pullbacks em suporte, breakouts de alta',
                'stop': 'Stops largos, trailing stop',
                'alvo': 'Targets extensos, deixar correr'
            },
            'trending_bear': {
                'estrategia': 'VENDER rallies, EVITAR compras',
                'setup': 'Pullbacks em resistência, breakouts de baixa',
                'stop': 'Stops largos, trailing stop',
                'alvo': 'Targets extensos, deixar correr'
            },
            'sideways': {
                'estrategia': 'RANGE trading - comprar suporte, vender resistência',
                'setup': 'Reversões nos extremos do range',
                'stop': 'Stops apertados fora do range',
                'alvo': 'Targets no meio/oposto do range'
            },
            'alta_volatilidade': {
                'estrategia': 'SCALPING ou FORA do mercado',
                'setup': 'Breakouts com volume, momentum',
                'stop': 'Stops muito apertados',
                'alvo': 'Targets rápidos, embolsar lucro'
            }
        }
        
        if regime_dominante[0] in regime_strategies:
            strategy = regime_strategies[regime_dominante[0]]
            print(f"   💡 Estratégia recomendada: {strategy['estrategia']}")
            print(f"   🎯 Setup: {strategy['setup']}")
            print(f"   🛡️ Stop: {strategy['stop']}")
            print(f"   🎖️ Alvo: {strategy['alvo']}")
        
        # Análise de transições
        transitions = []
        for i in range(1, len(regimes)):
            if regimes[i] != regimes[i-1]:
                transitions.append((regimes[i-1], regimes[i]))
        
        if transitions:
            print(f"\n🔄 MUDANÇAS DE REGIME ({len(transitions)} transições):")
            transition_counts = Counter(transitions)
            for (from_regime, to_regime), count in transition_counts.most_common(3):
                print(f"   {regime_emojis.get(from_regime, '❓')} → {regime_emojis.get(to_regime, '❓')}: {count}x")
            
            if len(transitions) > len(regimes) * 0.4:
                print(f"   ⚠️ ALTA INSTABILIDADE: Muitas mudanças de regime")
                print(f"   💡 Estratégia: Reduzir posição, aumentar cash")
        
        # Confiança média
        conf_media = np.mean(confidences)
        print(f"\n🎯 CONFIANÇA MÉDIA: {conf_media:.1f}%")
        
        if conf_media > 80:
            print(f"   💡 Alta confiança - Estratégias podem ser mais agressivas")
        elif conf_media < 60:
            print(f"   ⚠️ Baixa confiança - Reduzir risco, aguardar confirmação")
    
    def _temperature_insights(self, data, session_id):
        """Insights baseados na temperatura do mercado"""
        print("\n🌡️ INSIGHTS DE TEMPERATURA")
        print("-" * 50)
        
        if 'temperature' not in data:
            print("❌ Dados de temperatura não disponíveis")
            return
        
        temperatures = [t['temperatura_geral']['temperatura'] for t in data['temperature']]
        classifications = [t['temperatura_geral']['classificacao'] for t in data['temperature']]
        
        if len(temperatures) < 2:
            print("❌ Dados insuficientes")
            return
        
        # Temperatura atual vs média
        temp_atual = temperatures[-1]
        temp_media = np.mean(temperatures)
        temp_max = max(temperatures)
        
        print(f"🌡️ TEMPERATURA ATUAL: {temp_atual:.1f}°")
        print(f"📊 Temperatura média: {temp_media:.1f}° | Máxima: {temp_max:.1f}°")
        
        # Classificação atual
        class_atual = classifications[-1]
        temp_emojis = {
            'fria': '🧊',
            'morna': '🌡️',
            'quente': '🔥',
            'fervendo': '🌋'
        }
        
        print(f"📈 Status: {temp_emojis.get(class_atual, '❓')} {class_atual.upper()}")
        
        # Estratégias por temperatura
        temp_strategies = {
            'fria': {
                'contexto': 'Baixa atividade, mercado parado',
                'estrategia': 'AGUARDAR aquecimento ou SCALPING micro',
                'risco': 'Baixo volume pode gerar slippage',
                'oportunidade': 'Preparar para quando esquentar'
            },
            'morna': {
                'contexto': 'Atividade moderada, bom para operar',
                'estrategia': 'Trading normal, seguir setups',
                'risco': 'Condições normais de mercado',
                'oportunidade': 'Ambiente ideal para a maioria das estratégias'
            },
            'quente': {
                'contexto': 'Alta atividade, boa liquidez',
                'estrategia': 'Aumentar tamanho, aproveitar movimento',
                'risco': 'Maior volatilidade, ajustar stops',
                'oportunidade': 'Excelente para trends e breakouts'
            },
            'fervendo': {
                'contexto': 'Atividade extrema, máxima volatilidade',
                'estrategia': 'SCALPING ou REDUZIR exposição',
                'risco': 'Alto risco, movimentos erráticos',
                'oportunidade': 'Grandes movimentos mas difícil timing'
            }
        }
        
        if class_atual in temp_strategies:
            strategy = temp_strategies[class_atual]
            print(f"   💡 Contexto: {strategy['contexto']}")
            print(f"   🎯 Estratégia: {strategy['estrategia']}")
            print(f"   ⚠️ Risco: {strategy['risco']}")
            print(f"   🌟 Oportunidade: {strategy['oportunidade']}")
        
        # Análise de tendência de temperatura
        if len(temperatures) >= 3:
            últimas_3 = temperatures[-3:]
            if all(últimas_3[i] < últimas_3[i+1] for i in range(len(últimas_3)-1)):
                print(f"\n🔥 ESQUENTANDO RAPIDAMENTE!")
                print(f"   💡 Estratégia: Preparar para aumento de volatilidade")
            elif all(últimas_3[i] > últimas_3[i+1] for i in range(len(últimas_3)-1)):
                print(f"\n❄️ ESFRIANDO RAPIDAMENTE!")
                print(f"   💡 Estratégia: Reduzir posições, mercado pode parar")
    
    def _institutional_flow_insights(self, data, session_id):
        """Insights sobre fluxo institucional"""
        print("\n🏦 INSIGHTS DE FLUXO INSTITUCIONAL")
        print("-" * 50)
        
        if 'snapshots' not in data:
            print("❌ Dados de fluxo não disponíveis")
            return
        
        snapshots = data['snapshots']
        if len(snapshots) < 2:
            print("❌ Dados insuficientes")
            return
        
        # Extrair dados de fluxo
        fluxos_inst = [s['fluxo']['percentual_institucional'] for s in snapshots]
        fluxos_varejo = [s['fluxo']['percentual_varejo'] for s in snapshots]
        dominios = [s['fluxo']['dominio'] for s in snapshots]
        
        # Fluxo atual
        fluxo_inst_atual = fluxos_inst[-1]
        fluxo_varejo_atual = fluxos_varejo[-1]
        dominio_atual = dominios[-1]
        
        print(f"📊 FLUXO ATUAL:")
        print(f"   🏦 Institucional: {fluxo_inst_atual:.1f}%")
        print(f"   🏪 Varejo: {fluxo_varejo_atual:.1f}%")
        print(f"   👑 Domínio: {dominio_atual}")
        
        # Média da sessão
        fluxo_inst_medio = np.mean(fluxos_inst)
        fluxo_varejo_medio = np.mean(fluxos_varejo)
        
        print(f"\n📈 MÉDIAS DA SESSÃO:")
        print(f"   🏦 Inst. médio: {fluxo_inst_medio:.1f}%")
        print(f"   🏪 Varejo médio: {fluxo_varejo_medio:.1f}%")
        
        # Estratégias baseadas no fluxo
        if fluxo_inst_atual > 60:
            print(f"\n💪 DOMÍNIO INSTITUCIONAL FORTE")
            print(f"   💡 Estratégia: SEGUIR direção institucional")
            print(f"   🎯 Setup: Entrar na direção do smart money")
            print(f"   ⏰ Timing: Institucionais raramente erram tendência")
            
        elif fluxo_varejo_atual > 35:
            print(f"\n🏪 VAREJO ATIVO")
            print(f"   💡 Estratégia: CONTRARIAN - varejo costuma errar extremos")
            print(f"   🎯 Setup: Aguardar reversão quando varejo dominar")
            print(f"   ⚠️ Risco: Só funciona em extremos, não em tendências")
            
        elif dominio_atual == 'equilibrado':
            print(f"\n⚖️ FLUXO EQUILIBRADO")
            print(f"   💡 Estratégia: AGUARDAR definição ou RANGE trading")
            print(f"   🎯 Setup: Mercado sem direção clara")
            print(f"   ⏰ Timing: Paciência até alguém assumir controle")
        
        # Análise de mudança de domínio
        if len(dominios) > 1:
            mudancas_dominio = sum(1 for i in range(1, len(dominios)) if dominios[i] != dominios[i-1])
            
            if mudancas_dominio > len(dominios) * 0.3:
                print(f"\n🔄 ALTA ROTATIVIDADE DE DOMÍNIO")
                print(f"   ⚠️ Mercado indeciso, ninguém assume controle")
                print(f"   💡 Estratégia: Reduzir posição, aumentar cash")
    
    def _identify_opportunities(self, data, session_id):
        """Identifica oportunidades específicas"""
        print("\n🌟 OPORTUNIDADES IDENTIFICADAS")
        print("-" * 50)
        
        opportunities = []
        
        # Oportunidade 1: Horário de pico com baixa volatilidade
        if 'trades' in data:
            df_trades = data['trades']
            hourly_stats = df_trades.groupby(df_trades['timestamp'].dt.hour).agg({
                'volume': 'sum',
                'price': 'std'
            })
            
            if not hourly_stats.empty:
                # Encontrar horário com alto volume e baixa volatilidade
                hourly_stats['score'] = hourly_stats['volume'] / (hourly_stats['price'] + 0.001)  # +0.001 para evitar div/0
                best_hour = hourly_stats['score'].idxmax()
                
                opportunities.append({
                    'tipo': 'TIMING',
                    'descricao': f'Horário {best_hour:02d}:00 - Alto volume, baixa volatilidade',
                    'estrategia': 'Ideal para operações maiores com menor slippage',
                    'confianca': '🟢 Alta'
                })
        
        # Oportunidade 2: Regime estável com alta confiança
        if 'regimes' in data and len(data['regimes']) > 0:
            confidences = [r['confianca'] for r in data['regimes']]
            regimes = [r['regime'] for r in data['regimes']]
            
            if np.mean(confidences) > 75:
                regime_dominante = Counter(regimes).most_common(1)[0][0]
                opportunities.append({
                    'tipo': 'REGIME',
                    'descricao': f'Regime {regime_dominante} com alta confiança ({np.mean(confidences):.1f}%)',
                    'estrategia': f'Seguir estratégia específica do regime {regime_dominante}',
                    'confianca': '🟢 Alta'
                })
        
        # Oportunidade 3: Fluxo institucional extremo
        if 'snapshots' in data and len(data['snapshots']) > 0:
            fluxos_inst = [s['fluxo']['percentual_institucional'] for s in data['snapshots']]
            fluxo_atual = fluxos_inst[-1]
            
            if fluxo_atual > 70:
                opportunities.append({
                    'tipo': 'FLUXO',
                    'descricao': f'Fluxo institucional extremo ({fluxo_atual:.1f}%)',
                    'estrategia': 'Seguir direção das instituições - raramente erram',
                    'confianca': '🟢 Alta'
                })
            elif fluxo_atual < 30:
                varejo_pct = [s['fluxo']['percentual_varejo'] for s in data['snapshots']][-1]
                if varejo_pct > 35:
                    opportunities.append({
                        'tipo': 'CONTRARIAN',
                        'descricao': f'Varejo dominando ({varejo_pct:.1f}%) vs Inst. baixo ({fluxo_atual:.1f}%)',
                        'estrategia': 'Possível reversão - varejo costuma marcar extremos',
                        'confianca': '🟡 Média'
                    })
        
        # Oportunidade 4: Temperatura em transição
        if 'temperature' in data and len(data['temperature']) >= 3:
            temps = [t['temperatura_geral']['temperatura'] for t in data['temperature'][-3:]]
            
            # Aquecimento consistente
            if all(temps[i] < temps[i+1] for i in range(len(temps)-1)) and temps[-1] > temps[0] * 1.5:
                opportunities.append({
                    'tipo': 'TEMPERATURA',
                    'descricao': f'Aquecimento rápido: {temps[0]:.1f}° → {temps[-1]:.1f}°',
                    'estrategia': 'Preparar para aumento de volatilidade e oportunidades',
                    'confianca': '🟢 Alta'
                })
        
        # Mostrar oportunidades encontradas
        if opportunities:
            for i, opp in enumerate(opportunities, 1):
                print(f"{i}. {opp['tipo']}: {opp['descricao']}")
                print(f"   💡 Estratégia: {opp['estrategia']}")
                print(f"   🎯 Confiança: {opp['confianca']}")
                print()
        else:
            print("❌ Nenhuma oportunidade clara identificada")
            print("💡 Considere aguardar melhores condições de mercado")
    
    def _strategic_recommendations(self, data, session_id):
        """Gera recomendações estratégicas finais"""
        print("\n🎯 RECOMENDAÇÕES ESTRATÉGICAS")
        print("-" * 50)
        
        recommendations = []
        
        # Análise geral dos dados
        has_trades = 'trades' in data and len(data['trades']) > 0
        has_regimes = 'regimes' in data and len(data['regimes']) > 0
        has_temperature = 'temperature' in data and len(data['temperature']) > 0
        has_snapshots = 'snapshots' in data and len(data['snapshots']) > 0
        
        # Recomendação de risco
        risk_factors = 0
        risk_details = []
        
        if has_regimes:
            regimes = [r['regime'] for r in data['regimes']]
            if regimes.count('alta_volatilidade') > len(regimes) * 0.3:
                risk_factors += 2
                risk_details.append("Alta volatilidade frequente")
            
            # Mudanças frequentes de regime
            mudancas = sum(1 for i in range(1, len(regimes)) if regimes[i] != regimes[i-1])
            if mudancas > len(regimes) * 0.4:
                risk_factors += 1
                risk_details.append("Mercado muito instável")
        
        if has_temperature:
            temps = [t['temperatura_geral']['temperatura'] for t in data['temperature']]
            if np.std(temps) > 5:  # Alta variação de temperatura
                risk_factors += 1
                risk_details.append("Temperatura muito variável")
        
        # Determinar nível de risco
        if risk_factors >= 3:
            risk_level = "🔴 ALTO"
            recommendations.append("REDUZIR posições e aumentar cash")
            recommendations.append("Usar stops mais apertados")
            recommendations.append("Preferir scalping a swing trades")
        elif risk_factors >= 1:
            risk_level = "🟡 MÉDIO"
            recommendations.append("Manter tamanho normal das posições")
            recommendations.append("Atenção extra aos sinais de mudança")
            recommendations.append("Diversificar estratégias")
        else:
            risk_level = "🟢 BAIXO"
            recommendations.append("Ambiente favorável para aumentar posições")
            recommendations.append("Pode seguir estratégias mais agressivas")
        
        print(f"🎯 NÍVEL DE RISCO: {risk_level}")
        if risk_details:
            print(f"   Fatores: {', '.join(risk_details)}")
        
        print(f"\n📋 RECOMENDAÇÕES:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
        
        # Resumo executivo
        print(f"\n📊 RESUMO EXECUTIVO:")
        
        # Determinar situação geral
        if has_regimes and has_snapshots:
            # Análise final baseada nos dados
            ultimo_regime = data['regimes'][-1]['regime'] if data['regimes'] else 'indefinido'
            ultima_confianca = data['regimes'][-1]['confianca'] if data['regimes'] else 0
            ultimo_fluxo_inst = data['snapshots'][-1]['fluxo']['percentual_institucional'] if data['snapshots'] else 0
            
            situacao = "FAVORÁVEL" if ultima_confianca > 70 and ultimo_fluxo_inst > 50 else \
                      "CAUTELOSA" if ultima_confianca > 50 else "AGUARDAR"
            
            print(f"   Situação geral: {situacao}")
            print(f"   Regime atual: {ultimo_regime} ({ultima_confianca:.1f}% confiança)")
            print(f"   Fluxo institucional: {ultimo_fluxo_inst:.1f}%")
            
            if situacao == "FAVORÁVEL":
                print(f"   💡 Momento bom para operar seguindo a estratégia do regime")
            elif situacao == "CAUTELOSA":
                print(f"   ⚠️ Operar com cautela, preferir setups de alta probabilidade")
            else:
                print(f"   🛑 Melhor aguardar condições mais claras")
        
        print(f"\n✅ Análise concluída às {datetime.now().strftime('%H:%M:%S')}")

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(description='Market Insights - WINV25')
    parser.add_argument('--session', type=str, help='ID da sessão específica')
    parser.add_argument('--data-dir', default='./data', help='Diretório dos dados')
    
    args = parser.parse_args()
    
    insights = MarketInsights(args.data_dir)
    
    if len(insights.sessions) == 0:
        print("❌ Nenhuma sessão encontrada! Execute o profit_dll_monitor.py primeiro.")
        return
    
    print(f"📋 SESSÕES DISPONÍVEIS: {list(insights.sessions.keys())}")
    
    if args.session:
        session_id = args.session
    else:
        # Usar sessão mais recente
        session_id = max(insights.sessions.keys())
        print(f"\n🔍 Analisando sessão mais recente: {session_id}")
    
    try:
        insights.generate_trading_insights(session_id)
    except Exception as e:
        print(f"❌ Erro durante análise: {e}")

if __name__ == "__main__":
    main()