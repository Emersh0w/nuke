import discord
from discord.ext import commands
import random
import string
import os 
from dotenv import load_dotenv

load_dotenv() 
TOKEN = os.getenv('DISCORD_TOKEN')

# --- Configuração do Bot ---
intents = discord.Intents.default()
# Certifique-se de que todas as intents necessárias para gerenciamento de canais estejam ativas no Portal
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# --- Funções Auxiliares ---

def gerar_string_aleatoria(tamanho=10):
    """Gera uma string aleatória de letras e números para nomes de canais/mensagens."""
    caracteres = string.ascii_letters + string.digits
    return ''.join(random.choice(caracteres) for _ in range(tamanho))

# --- Eventos do Bot ---

@bot.event
async def on_ready():
    """Confirma que o bot está online e pronto."""
    print(f'Bot logado como {bot.user}')

# --- O Comando de Destruição (COM CORREÇÃO DE ERRO 404) ---

@bot.command()
async def iniciar(ctx):
    """Comando para iniciar a sequência de 'destruição' do servidor."""
    
    # 1. Confirmação inicial (SEGURA)
    await ctx.send("🚨 **INICIANDO O NUKE:**")
    
    if not ctx.guild:
        # Se for um DM, a lógica de apagar canais não se aplica.
        await ctx.send("Este comando só pode ser usado em um servidor.")
        return
    
    canal_comando_id = ctx.channel.id # Salva o ID do canal onde o comando foi enviado

    # --- FASE 1: Apagar Todos os Canais ---
    canais_apagados = 0
    try:
        # Percorre todos os canais do servidor.
        for channel in list(ctx.guild.channels): # Usamos list() para evitar problemas enquanto iteramos e apagamos
            if channel.id == canal_comando_id:
                # Pula o canal atual (onde o comando foi enviado) para apagar por último.
                continue
            
            await channel.delete()
            canais_apagados += 1
            
        # Agora apaga o canal onde o comando foi digitado.
        await ctx.channel.delete()
        canais_apagados += 1
        
    except Exception as e:
        # Se houver erro aqui (provavelmente de permissão), não há canal para enviar a resposta!
        print(f"❌ ERRO GRAVE na FASE 1: Falha ao apagar canais. O bot precisa de permissão de Administrador/Gerenciar Canais. Erro: {e}")
        # Continuamos para a FASE 2, esperando criar um canal para relatar o erro.

    # --- FASE 2: Criar Canais Aleatórios ---
    
    NUM_CANAIS = 15 
    novos_canais = []
    
    try:
        # Cria todos os novos canais.
        for _ in range(NUM_CANAIS):
            nome_canal = gerar_string_aleatoria(12) 
            novo_canal = await ctx.guild.create_text_channel(nome_canal)
            novos_canais.append(novo_canal)
            
        # Define o primeiro canal criado como o canal de status seguro.
        canal_de_status = novos_canais[0]

        # AGORA é seguro enviar a confirmação de que a FASE 1 e FASE 2 funcionaram!
        await canal_de_status.send(f"💣 **FASE 1 COMPLETA:** {canais_apagados} canais antigos foram apagados.")
        await canal_de_status.send(f"🏗️ **FASE 2 COMPLETA:** {NUM_CANAIS} canais de texto aleatórios criados.")

    except Exception as e:
        print(f"❌ ERRO CRÍTICO na FASE 2: Falha ao criar novos canais. O bot está preso sem canais.")
        return # Para a execução se não conseguir criar novos canais

    # --- FASE 3: Enviar Mensagens Aleatórias ---
    
    await canal_de_status.send("💬 **FASE 3:** Iniciando o envio de mensagens de spam aleatórias em todos os novos canais...")
    
    NUM_MENSAGENS_POR_CANAL = 5 
    
    for canal in novos_canais:
        try:
            # O bot envia o spam
            for i in range(NUM_MENSAGENS_POR_CANAL):
                mensagem_spam = gerar_string_aleatoria(random.randint(50, 200)) 
                await canal.send(mensagem_spam)
                
            # Mensagem final de caos
            await canal.send(f"***NUKADO! NUKADO! NUKADO!***")
        
        except Exception as e:
            # Apenas registra o erro se não conseguir enviar em um canal específico
            print(f"Erro ao enviar mensagem no canal {canal.name}: {e}")

    await canal_de_status.send("🎉 **NUKER COMPLETO!** O pior bot do Discord fez seu trabalho. 🎉")

# --- Execução do Bot ---
if TOKEN:
    bot.run(TOKEN)
else:
    print("ERRO: A variável DISCORD_TOKEN não foi encontrada no arquivo .env ou no ambiente.")