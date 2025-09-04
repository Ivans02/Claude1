#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simples para atualizar configuração ML diariamente
USO: python update_ml_config.py (executar no final do dia se quiser)
"""

import os
import sys
from datetime import datetime
from pathlib import Path

def check_and_update():
    """Verifica se precisa atualizar e executa se necessário"""
    
    print("VERIFICACAO RAPIDA DA CONFIGURACAO ML")
    print("=" * 50)
    
    # Verificar se há dados significativos de hoje
    today_str = datetime.now().strftime("%Y%m%d")
    data_dir = Path("data")
    
    # Contar arquivos de trades de hoje
    trade_files = list(data_dir.glob(f"trades/trades_{today_str}_*.csv"))
    
    if not trade_files:
        print("❌ Nenhum dado de hoje encontrado")
        print("💡 Execute apenas após um dia de coleta de dados")
        return False
    
    # Verificar tamanho dos arquivos
    total_size = sum(f.stat().st_size for f in trade_files) / (1024*1024)  # MB
    
    print(f"📊 Dados de hoje: {len(trade_files)} arquivo(s), {total_size:.1f}MB")
    
    if total_size < 10:  # Menos de 10MB
        print("⚠️ Poucos dados coletados hoje - atualização pode não ser necessária")
        response = input("Continuar mesmo assim? (s/N): ").lower()
        if response != 's':
            print("✅ OK - mantendo configuração atual")
            return True
    
    # Executar atualização automática
    print("\n🔄 Executando atualização automática...")
    try:
        from auto_update_config import AutoConfigUpdater
        updater = AutoConfigUpdater()
        success = updater.run_ml_insights_if_needed()
        
        if success:
            print("✅ SUCESSO - Configuração atualizada para amanhã!")
        else:
            print("⚠️ Problema na atualização - usando configuração anterior")
            
        return success
        
    except ImportError:
        print("❌ Módulo auto_update_config não encontrado")
        print("💡 Execute: python ml_insights_hoje.py")
        return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h']:
        print("""
USO: python update_ml_config.py

QUANDO USAR:
✅ Final do dia após coleta significativa de dados
✅ Quando quiser refinar os thresholds 
✅ Semanalmente para manutenção

QUANDO NÃO USAR:
❌ Todos os dias automaticamente
❌ Quando houve poucos trades
❌ Se não houve mudanças no mercado

O sistema já carrega automaticamente a configuração existente.
Este script é OPCIONAL para refinamentos baseados em novos dados.
        """)
        return
    
    print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    success = check_and_update()
    
    print(f"\n" + "=" * 50)
    if success:
        print("🎯 PRONTO PARA AMANHÃ!")
        print("O monitor_gui.py usará a configuração otimizada automaticamente")
    else:
        print("⚠️ Verificar problemas - mas sistema ainda funcionará com config anterior")

if __name__ == "__main__":
    main()