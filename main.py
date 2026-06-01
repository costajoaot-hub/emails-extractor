import os
import re
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# =================================================================
# CONFIGURAÇÕES DE CAMINHOS (DINÂMICOS)
# =================================================================
# Obtém a pasta onde o script está guardado
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define os nomes dos ficheiros (devem estar na mesma pasta do script)
FICHEIRO_ENTRADA = os.path.join(BASE_DIR, "lista_contactos.xlsx")
FICHEIRO_SAIDA = os.path.join(BASE_DIR, "resultados_extracao.xlsx")
# =================================================================

def iniciar_navegador():
    """Inicia uma instância isolada do browser para automação."""
    chrome_options = Options()
    chrome_options.add_argument('--start-maximized')
    
    # Define uma pasta temporária para o perfil dentro da pasta do projeto
    temp_profile = os.path.join(BASE_DIR, "browser_session_temp")
    chrome_options.add_argument(f'--user-data-dir={temp_profile}')
    
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    servico = Service(ChromeDriverManager().install())
    navegador = webdriver.Chrome(service=servico, options=chrome_options)
    return navegador

def extrair_dados_plataforma(navegador, url):
    """Navega na página e extrai o Email decifrando a lógica de proteção dinâmica."""
    navegador.get(url)
    
    try:
        WebDriverWait(navegador, 5).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
    except:
        pass
        
    time.sleep(2.5)  # Tempo de espera para carregamento de elementos dinâmicos
    
    email_extraido = "Não Encontrado"
    estado_registo = "Não Encontrado"
    
    try:
        # --- 1. CAPTURA DE LINKS COM PROTEÇÃO ONCLICK ---
        links = navegador.find_elements(By.TAG_NAME, "a")

        for l in links:
            onclick_txt = l.get_attribute("onclick") or ""
            
            if "secure" in onclick_txt.lower() or "mailto" in onclick_txt.lower():
                try:
                    # Executa o clique via script para contornar proteções
                    navegador.execute_script("arguments[0].click();", l)
                    time.sleep(0.5)
                    
                    href_atualizado = l.get_attribute("href") or ""
                    if "mailto:" in href_atualizado.lower():
                        email_limpo = href_atualizado.replace("mailto:", "").replace("Mailto:", "").strip()
                        if "@" in email_limpo:
                            email_extraido = email_limpo.lower()
                            break
                except:
                    pass
                
                # Método alternativo: Decifrar texto do 'onclick' via Regex
                partes_texto = re.findall(r"'(.*?)'", onclick_txt)
                if partes_texto:
                    partes_limpas = [p for p in partes_texto if p not in ["secure", "@", "mailto:", "ma", "i", "lto", ":"]]
                    if len(partes_limpas) >= 2:
                        user = partes_limpas[0]
                        dominio = partes_limpas[-1]
                        email_extraido = f"{user}@{dominio}".lower().strip()
                        break

        # --- 2. EXTRAÇÃO DE INFORMAÇÕES DE TABELAS ---
        linhas_tr = navegador.find_elements(By.TAG_NAME, "tr")
        for tr in linhas_tr:
            texto_tr = tr.text
            # Termos genéricos para busca de estado
            if any(termo in texto_tr for termo in ["Estado", "Situação", "Status"]):
                celulas = tr.find_elements(By.TAG_NAME, "td")
                if len(celulas) > 1:
                    valor = celulas[1].text.strip()
                    if len(valor) > 2:
                        estado_registo = valor
                        break
                
    except Exception as e:
        print(f"Aviso: Não foi possível analisar todos os elementos: {e}")
        
    return email_extraido, estado_registo

def executar_automacao():
    print(f"Iniciando leitura de: {FICHEIRO_ENTRADA}")
    if not os.path.exists(FICHEIRO_ENTRADA):
        print("Erro: O ficheiro Excel de entrada não foi encontrado na pasta do script.")
        return

    df = pd.read_excel(FICHEIRO_ENTRADA)
    
    # Identifica a coluna de email de forma flexível
    coluna_id = None
    for c in df.columns:
        if "email" in str(c).lower():
            coluna_id = c
            break
            
    if not coluna_id:
        print("Erro: Não foi encontrada uma coluna de identificação/email.")
        return
        
    navegador = iniciar_navegador()
    
    emails_novos = []
    estados = []
    total = len(df)
    
    # --- PROCESSO DE AUTENTICAÇÃO ---
    # URL genérica - o utilizador deve preencher no uso real
    URL_LOGIN = "https://exemplo.plataforma.edu/login" 
    navegador.get(URL_LOGIN)
    
    print("\n" + "="*70)
    print("[AUTENTICAÇÃO MANUAL] Por favor, realize o login na plataforma.")
    print("O script aguardará 60 segundos antes de iniciar a extração...")
    print("="*70 + "\n")
    
    time.sleep(60)

    for idx, row in df.iterrows():
        identificador = str(row[coluna_id])
        numeros = re.findall(r'\d+', identificador)
        codigo = "".join(numeros) if numeros else None
        
        if codigo:
            # Constrói URL genérica baseada no ID extraído
            url_consulta = f"https://exemplo.plataforma.edu/consulta?id={codigo}"
            
            print(f"[{idx+1}/{total}] Processando ID: {codigo}...")
            email_res, status_res = extrair_dados_plataforma(navegador, url_consulta)
            print(f"    -> Resultado: {email_res} | {status_res}")
        else:
            email_res, status_res = "N/A", "N/A"
            
        emails_novos.append(email_res)
        estados.append(status_res)
        
    navegador.quit()
    
    # Salva os resultados
    df['Email_Extraido'] = emails_novos
    df['Estado_Registo'] = estados
    df.to_excel(FICHEIRO_SAIDA, index=False)
    print(f"\nProcesso concluído! Resultados guardados em: {FICHEIRO_SAIDA}")

if __name__ == "__main__":
    executar_automacao()
