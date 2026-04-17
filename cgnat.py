import ipaddress

def consultar_cgnat():
    print("--- Configuração de CGNAT Determinístico ---")
    
    try:
        # Configuração de Rede
        ip_pub_input = input("Range de IPs Públicos (ex: 45.xxx.yyy.zzz/24): ")
        ip_priv_input = input("Pool de IPs Privados (ex: 100.64.0.0/20): ")
        
        net_pub = list(ipaddress.ip_network(ip_pub_input))
        net_priv = list(ipaddress.ip_network(ip_priv_input))
        
        # Definição do Ratio (Razão de compartilhamento)
        print("\nEscolha a razão de compartilhamento (Ratio):")
        print("1. 1/64 (1008 portas)")
        print("2. 1/32 (2016 portas)")
        print("3. 1/16 (4032 portas)")
        print("4. Personalizado")
        
        opcao = input("Opção: ")
        
        if opcao == '1': ratio = 64
        elif opcao == '2': ratio = 32
        elif opcao == '3': ratio = 16
        elif opcao == '4': ratio = int(input("Digite o divisor (ex: 8 para 1/8): "))
        else: 
            print("Opção inválida, usando padrão 1/32.")
            ratio = 32

        porta_inicial = 1024
        # O calculo é baseado nas portas altas (65535 - 1024 = 64511 portas utilizáveis)
        tamanho_bloco = 64512 // ratio 
        
        print(f"\nConfigurado: {tamanho_bloco} portas por IP privado.")
        print(f"Capacidade: {len(net_pub) * ratio} IPs privados suportados neste range público.")
        print("-" * 50)

        while True:
            print("\nMENU DE CONSULTA:")
            print("1. Consultar IP e Porta única")
            print("2. Consultar múltiplos IPs/Portas (Lista)")
            print("S. Sair")
            
            sub_opcao = input("Escolha: ").lower()
            
            if sub_opcao == 's': break
            
            if sub_opcao == '1' or sub_opcao == '2':
                consultas = []
                if sub_opcao == '1':
                    ip_alvo = input("IP Público: ")
                    porta_alvo = int(input("Porta: "))
                    consultas.append((ip_alvo, porta_alvo))
                else:
                    qtd = int(input("Quantas consultas deseja fazer? "))
                    for i in range(qtd):
                        ip_a = input(f"[{i+1}] IP Público: ")
                        port_a = int(input(f"[{i+1}] Porta: "))
                        consultas.append((ip_a, port_a))

                print("\n" + "="*50)
                print(f"{'IP PÚBLICO':<20} | {'PORTA':<7} | {'IP PRIVADO':<15}")
                print("-" * 50)
                
                for ip_a, port_a in consultas:
                    try:
                        ip_obj = ipaddress.ip_address(ip_a)
                        if ip_obj not in net_pub:
                            print(f"{ip_a:<20} | {port_a:<7} | FORA DO RANGE PUB")
                            continue
                        
                        if port_a < porta_inicial:
                            print(f"{ip_a:<20} | {port_a:<7} | PORTA RESERVADA")
                            continue

                        # Lógica Determinística
                        index_pub = net_pub.index(ip_obj)
                        salto_bloco = (port_a - porta_inicial) // tamanho_bloco
                        index_privado = index_pub + (salto_bloco * len(net_pub))
                        
                        if index_privado < len(net_priv):
                            print(f"{ip_a:<20} | {port_a:<7} | {net_priv[index_privado]}")
                        else:
                            print(f"{ip_a:<20} | {port_a:<7} | SEM MAP PRIVADO")
                            
                    except Exception as e:
                        print(f"Erro ao processar {ip_a}: {e}")
                print("="*50)

    except Exception as e:
        print(f"Erro na configuração inicial: {e}")

if __name__ == "__main__":
    consultar_cgnat()
