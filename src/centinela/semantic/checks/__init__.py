"""Reglas semánticas SEM001–SEM010, una clase por regla (patrón Strategy)."""

from centinela.semantic.checks.base import Check, ContextoSemantico
from centinela.semantic.checks.sem001 import Sem001
from centinela.semantic.checks.sem002 import Sem002
from centinela.semantic.checks.sem003 import Sem003
from centinela.semantic.checks.sem004 import Sem004
from centinela.semantic.checks.sem005 import Sem005
from centinela.semantic.checks.sem006 import Sem006
from centinela.semantic.checks.sem007 import Sem007
from centinela.semantic.checks.sem008 import Sem008
from centinela.semantic.checks.sem009 import Sem009
from centinela.semantic.checks.sem010 import Sem010

CHECKS: tuple[Check, ...] = (
    Sem001(),
    Sem002(),
    Sem003(),
    Sem004(),
    Sem005(),
    Sem006(),
    Sem007(),
    Sem008(),
    Sem009(),
    Sem010(),
)

__all__ = ["CHECKS", "Check", "ContextoSemantico"]
