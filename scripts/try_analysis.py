"""Analyze a player's most recent games with real Stockfish; print labeled moves and timings.
Usage: uv run python scripts/try_analysis.py <username> [number_of_games]"""

import sys
import time

import chess.engine
from sqlalchemy import or_, select

from chessmirror.analysis.analyze import analyze_game
from chessmirror.analysis.engine import DEPTH, white_cp
from chessmirror.db.models import Game
from chessmirror.db.session import make_session_factory

username = sys.argv[1].lower()
count = int(sys.argv[2]) if len(sys.argv) > 2 else 3

Session = make_session_factory()
with Session() as session:
    games = session.scalars(
        select(Game)
        .where(or_(Game.white_username == username, Game.black_username == username))
        .order_by(Game.ended_at.desc())  # newest first
        .limit(count)
    ).all()

print(f"Analyzing {len(games)} games at depth {DEPTH}")
with chess.engine.SimpleEngine.popen_uci(
    "stockfish"
) as engine:  # started ONCE, closed at the end
    for game in games:
        start = time.perf_counter()
        results = analyze_game(game.pgn, lambda board: white_cp(engine, board))
        seconds = time.perf_counter() - start
        print(f"\n{game.url}\n  {len(results)} plies in {seconds:.1f} s")
        for r in results:
            if r.label:
                print(
                    f"  ply {r.ply:>3}  {r.color:5}  {r.san:8} drop {r.drop:5.1f}  {r.label}"
                )
