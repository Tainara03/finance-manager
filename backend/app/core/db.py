import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
path = Path(os.getenv('DATA_DIR', 'data')); path.mkdir(parents=True, exist_ok=True)
engine = create_engine(f'sqlite:///{path / "financeiro.db"}', connect_args={'check_same_thread': False})
Session = sessionmaker(bind=engine)
class Base(DeclarativeBase): pass
