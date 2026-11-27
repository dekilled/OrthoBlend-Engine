# OrthoBlend-Engine

Motor de fatiamento C++ do OrthoBlend, derivado do OrcaSlicer. O editor React/Three.js continua em [dekilled/OrthoBlend](https://github.com/dekilled/OrthoBlend).

## Base e estado

- Branch de integração: `orthoblend-engine`.
- Base upstream: OrcaSlicer `v2.4.2`, commit `8500fcdccaa10b5099ac20d252af3a7c560046f1`.
- Contrato atual: CLI Orca 2.4.2; presets, formatos e algoritmos permanecem os do upstream.
- Esta preparação ainda não fornece um binário OrthoBlend compilado nem uma release instalável.

## Integração Linux

No repositório do editor, `npm run engine:prepare` obtém esta branch. As dependências de compilação seguem o `build_linux.sh` e a documentação upstream. Após preparar o ambiente, execute `./build_linux.sh -dsi` no código do motor. Extraia a AppImage produzida e use `npm run engine:stage -- /caminho/squashfs-root` no editor para incorporar o pacote e os perfis.

O desktop prioriza o runtime incorporado; até ele existir, continua aceitando a instalação externa já configurada. OctoPrint é integrado pelo servidor do editor, separado do processo de fatiamento.

## Licença e atribuição

A licença AGPL-3.0 do OrcaSlicer e os avisos dos projetos anteriores permanecem em `LICENSE.txt`, `README.md` e nos arquivos de origem. A distribuição de binários deve preservar esses avisos e disponibilizar o código-fonte correspondente. Este fork não é uma distribuição oficial do OrcaSlicer.
