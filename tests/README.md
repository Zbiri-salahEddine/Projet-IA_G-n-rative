# Tests

- `tests/unit/`: tests unitaires
- `tests/integration/`: scripts de validation API et integration
- `tests/debug/`: scripts de debug ponctuels
- `tests/artifacts/`: sorties texte de tests

Exemples:

```powershell
python -m unittest tests.unit.test_engine tests.unit.test_pipeline tests.unit.test_genai -v
python tests\integration\test_api_direct.py
python tests\debug\run_debug.py
```
