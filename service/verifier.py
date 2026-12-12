"""Relit les sources de chaque decision active ; une page changee ou injoignable passe la decision a `a_reviser`.
A lancer chaque semaine (minuteur systemd ou cron)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import registre as R
c = R.connect(); print(R.verifier_sources(c)); print(R.stats(c)["revues_dues"], "revues dues")
