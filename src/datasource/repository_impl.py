from typing import List, Optional, Tuple

from sqlalchemy import and_, or_

from ..domain.model import Game
from .database import SessionFactory
from .mapper import GameDataMapper
from .model import GameRecord
from .repository import GameRepository


class SqlAlchemyGameRepository(GameRepository):
    def save(self, game: Game) -> Game:
        record = GameDataMapper.to_record(game)
        with SessionFactory() as session:
            session.merge(record)
            session.commit()
        return game

    def get(self, uuid: str) -> Optional[Game]:
        with SessionFactory() as session:
            record = session.get(GameRecord, uuid)
            if record is None:
                return None
            return GameDataMapper.to_domain(record)

    def get_all_by_status(self, status: str) -> List[Game]:
        with SessionFactory() as session:
            records = session.query(GameRecord).filter_by(status=status).all()
            return [GameDataMapper.to_domain(r) for r in records]

    def get_completed_games_by_user(self, user_uuid: str) -> List[Game]:
        with SessionFactory() as session:
            records = (
                session.query(GameRecord)
                .filter(
                    and_(
                        or_(
                            GameRecord.status.startswith("VICTORY_"),
                            GameRecord.status == "DRAW",
                        ),
                        or_(
                            GameRecord.player1_id == user_uuid,
                            GameRecord.player2_id == user_uuid,
                        ),
                    )
                )
                .all()
            )
            return [GameDataMapper.to_domain(r) for r in records]

    def get_leaderboard(self, n: int) -> List[Tuple[str, float]]:
        from collections import defaultdict

        stats: dict[str, dict[str, int]] = defaultdict(lambda: {"wins": 0, "losses": 0, "draws": 0})

        with SessionFactory() as session:
            records = (
                session.query(GameRecord)
                .filter(
                    or_(
                        GameRecord.status.startswith("VICTORY_"),
                        GameRecord.status == "DRAW",
                    )
                )
                .all()
            )

        for r in records:
            if r.status.startswith("VICTORY_"):
                winner_uuid = r.status[len("VICTORY_"):]
                for player_id in (r.player1_id, r.player2_id):
                    if player_id is None:
                        continue
                    if player_id == winner_uuid:
                        stats[player_id]["wins"] += 1
                    else:
                        stats[player_id]["losses"] += 1
            elif r.status == "DRAW":
                for player_id in (r.player1_id, r.player2_id):
                    if player_id is not None:
                        stats[player_id]["draws"] += 1

        leaderboard = []
        for uuid, s in stats.items():
            denominator = s["losses"] + s["draws"]
            ratio = s["wins"] / denominator if denominator > 0 else float(s["wins"])
            leaderboard.append((uuid, ratio))

        leaderboard.sort(key=lambda x: x[1], reverse=True)
        return leaderboard[:n]
