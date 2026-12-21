# DocAudit Engine — prévia de desenvolvimento

Licença: [Apache-2.0](LICENSE).

Motor local determinístico para auditoria cruzada de documentos, com evidências rastreáveis e regras JSON/YAML. Não exige IA ou envio de documentos à nuvem.

```powershell
python -m pip install -e ".[pdf,yaml]"
docaudit sample_documents/proposal.txt sample_documents/contract.txt --rules rulepacks/demo.json --out report.json
```

O exemplo contém três divergências intencionais e duas regras satisfeitas. Código de saída: 0 = verificações satisfeitas com escopo completo; 1 = divergências com escopo completo; 2 = cobertura incompleta, ambiguidade ou erro. Um resultado limpo não é garantia de conformidade normativa. PDF, DOCX, XLSX, PPTX e HTML têm extração parcial explicitamente informada; OCR, correções e IA são etapas futuras. Consulte o README em inglês para detalhes.

## Versão 0.1.0a3

A CLI permite `--version` e `--timeout 60` (limite de tempo configurável de 0,01 a 600 segundos). O processo de auditoria é encerrado se exceder o limite, sem emitir relatório de sucesso. Não é um isolamento de memória ou segurança completo. Consulte o [protocolo de teste independente](docs/pilot.md) e relate resultados reais com arquivos sintéticos na [issue pública](https://github.com/mateusmdsantos/docaudit-engine/issues/1).

## Versão 0.1.0a4

A opção --redact-evidence oculta texto extraído e valores capturados, mantendo identificadores e resultados. Não anonimiza os relatórios: nomes de arquivos, hashes e regras continuam presentes. O leitor YAML rejeita chaves duplicadas e aliases. Veja o [exemplo ocupacional sintético](docs/occupational-example.md) e a [documentação](docs/index.md).
