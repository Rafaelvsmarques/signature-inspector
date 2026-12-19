# Interview guide / Guia de entrevista

This AI-assisted synthetic laboratory demonstrates Python, byte offsets, hashing, validation, test design and cautious interpretation of evidence. It does not demonstrate independent signature or forensic certification.

## Perguntas

1. **O que significa ByteRange?** Pares de offset/comprimento indicam regiões de bytes selecionadas. O protótipo verifica somente a forma comum de dois segmentos, seus limites e lacuna.
2. **Como calcular o resumo selecionado?** Atualizar SHA-256 em sequência com os bytes dos dois intervalos, sem inserir delimitadores nem a lacuna.
3. **O hash selecionado coincide após anexar bytes?** Sim no fixture quando os intervalos originais não mudam. Isso não comprova assinatura válida nem mudança permitida.
4. **Por que SHA-256 não valida assinatura?** Um hash não comprova identidade ou autenticação. Uma validação completa exige interpretação da assinatura, verificação cryptográfica, certificado, confiança, timestamp e políticas aplicáveis.
5. **Múltiplos EOF e Prev comprovam revisões?** Não. São marcadores textuais que podem aparecer fora de estruturas relevantes; reconstrução de revisões exige parser apropriado.
6. **Qual o significado de confiança desconhecida?** A aplicação não verificou o estado criptográfico nem a cadeia de confiança. Não é sinônimo de assinatura inválida.
7. **Por que não integrar pdfsig agora?** A execução externa precisa de isolamento de rede e recursos, e não houve garantia dessas condições no ambiente.
8. **Qual risco de uma regex?** Pode localizar falsos marcadores ou não interpretar nomes codificados, arrays indiretos e streams. Não substitui um parser.

## Exercises

- Generate all three fixtures and compare full-file and selected-byte hashes.
- Inspect a ByteRange that exceeds file bounds and explain why no selected digest is reported.
- Modify a byte in the selected range of an exclusively synthetic copy and compare hashes.
- Design separate parser, CMS-validation and trust-policy layers with explicit unknown states.
- Propose independent offline process isolation and test strategy without using real documents.

True portfolio wording: “AI-assisted static inspection lab, tested on synthetic documents. Demonstrates SHA-256 range calculation and lexical checks; no signature validity or legal conclusions.” Claim independent ability only after reproducing and explaining the implementation yourself.
