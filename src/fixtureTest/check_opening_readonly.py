"""Prevent chronicle sampling from creating the native kaiqiao score."""
from pathlib import Path

source = (Path(__file__).resolve().parents[1] / 'main/java/net/guzhenren/daotu/DaotuOpening.java').read_text(encoding='utf-8')
method = source.split('boolean hasOpenedQiao(Player player)', 1)[1].split('/**', 1)[0]
assert 'getOrCreatePlayerScore' not in method, 'opening check creates missing native score'
assert 'getPlayerScoreInfo' in method, 'opening check must use read-only scoreboard access'
print('PASS: opening check uses read-only scoreboard access')
