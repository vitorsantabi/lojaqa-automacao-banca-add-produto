"""Gera uma cópia para entrega. Execute na raiz do projeto após a suíte."""
import io
import json
import os
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

PACOTE = Path('Equipe_Modulo10_Relatorios.zip')
PASTAS = [Path('playwright-report'), Path('test-results')]
JWT = re.compile(rb'eyJ[\w-]+\.[\w-]+\.[\w-]+')
OCULTO = b'[oculto]'


def limpar_rede(dados):
    linhas = []
    for linha in dados.splitlines():
        evento = json.loads(linha)
        for lado in ('request', 'response'):
            item = evento.get('snapshot', {}).get(lado, {})
            for cabecalho in item.get('headers', []):
                if cabecalho['name'].lower() in ('cookie', 'set-cookie', 'authorization'):
                    cabecalho['value'] = '[oculto]'
            for cookie in item.get('cookies', []):
                cookie['value'] = '[oculto]'
        linhas.append(json.dumps(evento, ensure_ascii=False).encode() + b'\n')
    return b''.join(linhas)


def limpar_trace(arquivo):
    # Manter os nomes internos preserva os vínculos com a timeline e o código-fonte.
    buffer = io.BytesIO()
    with ZipFile(arquivo) as origem, ZipFile(buffer, 'w', ZIP_DEFLATED) as destino:
        senhas = {'SellerPass123', 'UserPassword123'}
        senhas.update(os.getenv(k) for k in ('SELLER_PASSWORD', 'CLIENT_PASSWORD'))
        for nome in origem.namelist():
            if nome.startswith('resources/') and nome.endswith('.json'):
                try:
                    corpo = json.loads(origem.read(nome))
                except (ValueError, UnicodeError):
                    continue
                if isinstance(corpo, dict) and isinstance(corpo.get('password'), str):
                    senhas.add(corpo['password'])

        for nome in origem.namelist():
            dados = origem.read(nome)
            if nome.endswith('.network'):
                dados = limpar_rede(dados)
            if nome.endswith(('.network', '.trace', '.json', '.ts', '.txt')):
                dados = JWT.sub(OCULTO, dados)
                for senha in filter(None, senhas):
                    valor = senha
                    for _ in range(3):
                        dados = dados.replace(valor.encode(), OCULTO)
                        valor = json.dumps(valor, ensure_ascii=False)[1:-1]
            destino.writestr(origem.getinfo(nome), dados, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()


def main():
    for arquivo in ('playwright-report/index.html', 'test-results/results.json'):
        if not Path(arquivo).is_file():
            raise SystemExit(f'Relatório ausente em {arquivo}')

    temporario = PACOTE.with_suffix('.zip.tmp')
    with ZipFile(temporario, 'w', ZIP_DEFLATED) as pacote:
        for pasta in PASTAS:
            for arquivo in sorted(pasta.rglob('*')):
                if not arquivo.is_file() or arquivo.is_symlink():
                    continue
                if arquivo.suffix == '.zip':
                    pacote.writestr(arquivo.as_posix(), limpar_trace(arquivo))
                elif arquivo == Path('test-results/results.json'):
                    dados = arquivo.read_text(encoding='utf-8')
                    raiz = json.dumps(str(Path.cwd()) + os.sep, ensure_ascii=False)[1:-1]
                    pacote.writestr(arquivo.as_posix(), dados.replace(raiz, ''))
                else:
                    pacote.write(arquivo)
    temporario.replace(PACOTE)
    print(f'Pacote criado em {PACOTE}')


if __name__ == '__main__':
    main()
