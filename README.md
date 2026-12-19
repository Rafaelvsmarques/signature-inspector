# Signature Inspector

**PT-BR | [English](#english)**

Laboratório local de inspeção lexical da estrutura de PDFs **exclusivamente sintéticos**. Demonstra o cálculo de SHA-256, leitura básica de arrays `/ByteRange`, avaliação de limites e indicadores textuais de cobertura/revisão. **Não valida assinaturas digitais**, certificados, carimbo de tempo, integridade jurídica ou autoria. O estado de confiança retornado é sempre `unknown_not_evaluated`.

## Executar

Python 3.10+; nenhuma dependência externa. Na raiz do projeto:

```sh
python examples/create_fixture.py placeholder.pdf
python examples/create_fixture.py appended.pdf --variant appended
python examples/create_fixture.py unsigned.pdf --variant unsigned
python -m signature_inspector placeholder.pdf
python -m signature_inspector appended.pdf > inspection.json
python -m signature_inspector unsigned.pdf
python -m unittest discover -s tests -v
```

O gerador cria três variantes fictícias, sem assinatura CMS, certificado ou pessoa real. O objeto `/Sig` sintético é um exemplo **não referenciado** de estrutura aparente de assinatura; não representa assinatura válida ou autenticada. O gerador recusa sobrescrever arquivos. O inspetor recebe apenas um arquivo local de até 20 MiB e emite relatório JSON sem copiar os conteúdos do documento.

### O que observar na saída

- Hash integral SHA-256 e tamanho.
- Candidatos lexicais a `/ByteRange` (no máximo 64), quatro inteiros esperados, verificação de limites e forma de dois segmentos não sobrepostos, com lacuna e primeiro offset zero.
- SHA-256 dos dois intervalos e da concatenação dos bytes selecionados, sem interpretação de conteúdo CMS.
- Comprimento da lacuna e se parece com string hexadecimal. Aparência da lacuna **não prova** que representa assinatura.
- Bytes posteriores ao segundo intervalo, ocorrências textuais de `%%EOF`, `startxref`, `/Prev` e `/Type /Sig`; são apenas indicadores, não reconstrução de revisões PDF.
- Advertências de limite e confiança desconhecida.

O exemplo `appended` conserva os bytes selecionados da variante `placeholder` e acrescenta uma revisão sintética. Por isso o hash da concatenação permanece o mesmo enquanto o hash integral muda. Isso demonstra a diferença entre hashing de intervalos e hashing integral, **não** comprova que uma assinatura válida permanecesse válida após alterações. Um resultado sem candidatos também não demonstra ausência de assinaturas.

### Arquitetura e decisões

```mermaid
flowchart LR
 P[PDF sintético local] --> B[Leitura limitada]
 B --> H[SHA-256 integral]
 B --> L[Busca lexical limitada]
 L --> R[Verificar limites e forma]
 R --> G[SHA-256 dos intervalos]
 H --> J[Relatório JSON: confiança desconhecida]
 G --> J
```

A inspeção por regex usa somente biblioteca padrão, não decodifica streams, não interpreta JavaScript PDF, não resolve objetos/xrefs, não abre certificados, não consulta serviços e não executa ferramentas externas. A leitura é feita em modo binário somente leitura; não há garantia de segurança para PDFs arbitrários ou integridade da aquisição. Apenas arquivos controlados e fictícios devem ser usados. Um analisador PDF completo, CMS, validação de certificados, OCSP/CRL, assinaturas PAdES e timestamps confiáveis estão fora do escopo.

**Integração opcional pdfsig:** não incluída. A ferramenta estava presente, mas o ambiente não permitiu isolamento em namespace de rede. Para não prometer execução externa sem rede, mantivemos somente a rotina local que não inicia processos externos. Uma avaliação futura precisaria de ambiente isolado, limites de subprocesso e testes independentes.

**Estudo empresarial hipotético:** equipe de suporte e perícia em laboratório precisa entender o que um intervalo cobre antes de escalar a validação de assinaturas. O relatório ajuda a formular perguntas de investigação, não atesta documento. Sem clientes, laudos, documentos judiciais ou dados pessoais reais.

Validação local: **11/11 testes**, Python 3.12.16. Inclui geração/inspeção CLI real em subprocesso, comparação SHA-256 do arquivo antes/depois, cobertura fora dos limites, sobreposição, limite de candidatos, marcadores e variante incremental. CI incluída, ainda não executada remotamente.

Veja [segurança e limitações](SECURITY.md), [guia de entrevista](INTERVIEW_GUIDE.md), [uso de IA](AI_USAGE.md).

---

## English

Signature Inspector is an offline **synthetic PDF** structure-inspection lab. It computes full-file and selected-byte SHA-256, locates simple lexical ByteRange candidates, checks bounds and a two-segment shape, and reports revision-like textual markers. **It does not validate digital signatures, legal status, CMS, signer identity, certificates or timestamp trust.** Trust status is always `unknown_not_evaluated`.

### Run

Python 3.10+; no third-party packages.

```sh
python examples/create_fixture.py placeholder.pdf
python examples/create_fixture.py appended.pdf --variant appended
python -m signature_inspector placeholder.pdf
python -m signature_inspector appended.pdf
python -m unittest discover -s tests -v
```

The optional `unsigned` fixture contains no signature-shaped object. The placeholder fixture has an intentionally unreferenced signature-shaped dictionary with a dummy hexadecimal gap; it is not a real signature. The appended fixture retains selected bytes and adds a fictional revision; full-file SHA-256 changes but selected-byte SHA-256 remains equal. This distinction does **not** imply continued signature validity. The generator refuses overwrite; the scanner reads files up to 20 MiB, checks at most 64 candidates, and emits a JSON report. An absent lexical marker does not prove the document is unsigned.

This is a bounded lexical scanner, not a parser. Encoded names, streams, indirect arrays and comments may be missed or misidentified. It does not resolve objects, xrefs, transformations, document permissions or signed revision history. It does not run external processes. Although local pdfsig was present, no integration was built because network-namespace isolation was unavailable and offline execution of an external tool could not be guaranteed.

**Validation:** 11/11 local tests passed on Python 3.12.16, including actual CLI subprocesses and a before/after file digest comparison. No remote CI run, Windows execution, parser safety assessment, forensic/legal validation, trust-chain evaluation or benchmark was performed.

Read [security limitations](SECURITY.md), [interview guide](INTERVIEW_GUIDE.md), and [AI development disclosure](AI_USAGE.md).
