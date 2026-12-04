# Mural Ubíquo

Aplicação de mural compartilhado com uma interface de projetor e clientes
mobile. O backend usa FastAPI e WebSockets para descoberta de dispositivos,
pareamento por PIN e publicação/consumo de tuplas.

## Requisitos

- Python 3.9 ou superior
- Navegador moderno com suporte a JavaScript e WebSockets

## Instalação e execução

No Linux ou macOS, a partir da raiz do repositório:

```bash
cd ubiquitous-board/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi "uvicorn[standard]"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Mantenha o terminal aberto enquanto usa a aplicação. O servidor serve tanto a
API quanto os arquivos da interface. É importante iniciá-lo dentro da pasta
`ubiquitous-board/backend`, pois os caminhos da interface são relativos a essa
pasta.

Abra `http://localhost:8000/` em uma tela de projetor ou desktop. A interface
escolhe a visão do projetor em telas com largura de pelo menos 768 px. Para
abrir a visão mobile no mesmo computador, use
`http://localhost:8000/?role=mobile`.

### Acesso por outro dispositivo na mesma rede

Descubra o endereço IP local do computador que está rodando o servidor e abra
no celular:

```text
http://IP_DO_COMPUTADOR:8000/?role=mobile
```

Por exemplo: `http://192.168.1.25:8000/?role=mobile`. Os dispositivos precisam
estar na mesma rede, e o firewall deve permitir conexões na porta `8000`.

No Windows PowerShell, os comandos equivalentes para criar e ativar o ambiente
virtual são:

```powershell
cd ubiquitous-board/backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install fastapi "uvicorn[standard]"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Como testar

Não há uma suíte de testes automatizados configurada no repositório. Para
validar as principais funções manualmente:

1. Inicie o servidor e abra `http://localhost:8000/` em uma janela larga para
   exibir a visão do projetor.
2. Abra `http://localhost:8000/?role=mobile` em outra janela ou dispositivo.
3. Na visão mobile, informe um nome e clique em **Entrar no Ambiente**.
4. Clique em **Gerar Código na Tela**. Confira se o PIN aparece no projetor,
   informe-o no celular e clique em **Validar Presença Física**.
5. Depois do pareamento, publique uma nota ou URL. Confira se a tupla aparece
   no mural e na lista do dispositivo mobile.
6. Clique na tupla na visão mobile para consumi-la (operação IN) e confira se
   ela desaparece das duas visões.
7. Alterne o botão de rede para testar o modo de baixa banda. Opcionalmente,
   desmarque **Manter renovação automática de Lease** e aguarde mais de 10
   segundos para verificar a expiração do dispositivo.

Para uma verificação rápida de que o servidor está respondendo, execute em
outro terminal:

```bash
curl -i http://localhost:8000/
curl http://localhost:8000/api/cooltown-beacon
```
