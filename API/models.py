from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship

db = SQLAlchemy()

# Tabel Penghubung Anime <-> Character (Many-to-Many)
anime_character = db.Table('anime_character',
    db.Column('anime_id', db.Integer, db.ForeignKey('anime.id'), primary_key=True),
    db.Column('character_id', db.Integer, db.ForeignKey('character.id'), primary_key=True)
)

# 1. Tabel Studio
class Studio(db.Model):
    __tablename__ = 'studio'
    id = db.Column(db.Integer, primary_key=True)
    nama_studio = db.Column(db.String(100), unique=True, nullable=False)
    negara = db.Column(db.String(50))
    anime_list = relationship("Anime", backref="studio") # One-to-Many

    def to_dict(self):
        return {'id': self.id, 'nama_studio': self.nama_studio, 'negara': self.negara}

# 2. Tabel Genre (Tidak berelasi langsung ke Anime, hanya daftar data)
class Genre(db.Model):
    __tablename__ = 'genre'
    id = db.Column(db.Integer, primary_key=True)
    nama_genre = db.Column(db.String(50), unique=True, nullable=False)

    def to_dict(self):
        return {'id': self.id, 'nama_genre': self.nama_genre}

# 3. Tabel Character
class Character(db.Model):
    __tablename__ = 'character'
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    peran_utama = db.Column(db.Boolean, default=True)
    
    # Relasi Many-to-Many ke Anime
    anime_list = relationship("Anime", secondary=anime_character, lazy='subquery',
                           backref=db.backref('characters_in_anime', lazy=True))

    def to_dict(self):
        return {'id': self.id, 'nama': self.nama, 'peran_utama': self.peran_utama}

# 4. Tabel Anime
class Anime(db.Model):
    __tablename__ = 'anime'
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(255), unique=True, nullable=False)
    skor = db.Column(db.Numeric(2, 1), default=0.0)
    tahun_tayang = db.Column(db.Integer)
    sinopsis = db.Column(db.Text)
    
    # Kunci Asing ke Studio
    studio_id = db.Column(db.Integer, db.ForeignKey('studio.id'))
    
    # Relasi Many-to-Many ke Character
    characters = relationship("Character", secondary=anime_character, lazy='subquery',
                           backref=db.backref('anime_characters', lazy=True))

    def to_dict(self):
        # Ambil data genre untuk ditampilkan (asumsi genre ID 1=Action, 2=Fantasy)
        # Catatan: Karena Genre tidak berelasi langsung, ini hanya contoh representasi
        return {
            'id': self.id,
            'judul': self.judul,
            'skor': float(self.skor) if self.skor else 0.0,
            'tahun_tayang': self.tahun_tayang,
            'studio': self.studio.nama_studio if self.studio else None,
            'characters': [c.to_dict() for c in self.characters]
        }

# 5. Tabel User (untuk Otentikasi/Manajemen Pengguna - tidak digunakan di controller ini)
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)