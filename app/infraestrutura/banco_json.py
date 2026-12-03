import json
import threading
from collections.abc import Callable
from pathlib import Path


class BancoJson:
    """Arquivo JSON com escrita atômica. Um processo, uma trava."""

    def __init__(self, caminho: Path) -> None:
        self._caminho = caminho
        self._lock = threading.Lock()
        caminho.parent.mkdir(parents=True, exist_ok=True)
        if caminho.exists():
            try:
                self._dados = json.loads(caminho.read_text(encoding="utf-8"))
            except json.JSONDecodeError as erro:
                raise RuntimeError(
                    f"O arquivo {caminho} não está no formato esperado. Apague-o para recomeçar."
                ) from erro
            self._validar()
        else:
            self._dados = {"pacientes": [], "medicos": [], "consultas": []}
            self._gravar_sem_lock()

    def listar(self, colecao: str) -> list[dict]:
        with self._lock:
            return [dict(item) for item in self._dados[colecao]]

    def atualizar(self, colecao: str, alterar: Callable[[list[dict]], list[dict]]) -> None:
        with self._lock:
            atual = [dict(item) for item in self._dados[colecao]]
            self._dados[colecao] = alterar(atual)
            self._gravar_sem_lock()

    def _validar(self) -> None:
        if not isinstance(self._dados, dict):
            self._formato_invalido()
        for colecao in ("pacientes", "medicos", "consultas"):
            if not isinstance(self._dados.get(colecao), list):
                self._formato_invalido()

    def _formato_invalido(self) -> None:
        raise RuntimeError(
            f"O arquivo {self._caminho} não está no formato esperado. Apague-o para recomeçar."
        )

    def _gravar_sem_lock(self) -> None:
        temporario = self._caminho.with_suffix(".tmp")
        temporario.write_text(
            json.dumps(self._dados, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporario.replace(self._caminho)
