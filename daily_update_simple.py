#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from datetime import datetime
from pathlib import Path

def main():
    print("ATUALIZACAO DIARIA DA CONFIGURACAO ML")
    print("=" * 50)
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # Verificar se há dados de hoje
    today_str = datetime.now().strftime("%Y%m%d")
    data_dir = Path("data")
    
    trade_files = list(data_dir.glob(f"trades/trades_{today_str}_*.csv"))
    
    if not trade_files:
        print("\nNENHUM DADO DE HOJE - Pulando atualizacao")
        print("Execute apenas apos um dia de coleta significativa")
        return
    
    # Verificar tamanho
    total_size = sum(f.stat().st_size for f in trade_files) / (1024*1024)
    print(f"\nDados encontrados: {len(trade_files)} arquivos, {total_size:.1f}MB")
    
    if total_size < 5:  # Menos de 5MB
        print("POUCOS DADOS - Atualizacao provavelmente desnecessaria")
        print("Configuracao atual sera mantida")
        return
    
    print("\nExecutando atualizacao automatica...")
    
    try:
        import subprocess
        result = subprocess.run(['python', 'auto_update_config.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("SUCESSO - Configuracao atualizada!")
            print("Amanha o sistema usara os novos thresholds")
        else:
            print("ERRO - Mantendo configuracao anterior")
            
    except Exception as e:
        print(f"ERRO: {e}")
    
    print(f"\n{'='*50}")
    print("RESUMO:")
    print("- Sistema SEMPRE funcionara amanha (com ou sem atualizacao)")
    print("- Configuracao eh carregada automaticamente")  
    print("- Esta atualizacao eh OPCIONAL para refinamento")

if __name__ == "__main__":
    main()