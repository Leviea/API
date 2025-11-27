from flask import Flask, request, jsonify
from config import Config
# Import semua Model
from models import db, Anime, Genre, Studio, Character, User

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Fungsi Pembantu untuk operasi CRUD dasar
def crud_resource(model):
    """Membuat blueprint untuk operasi CRUD GET, POST, PUT, DELETE."""
    
    @app.route(
        f'/{model.__tablename__}',
        methods=['GET'],
        endpoint=f'{model.__tablename__}_list'
    )
    def get_all():
        data = model.query.all()
        return jsonify({
            'status': 'success',
            'data': [d.to_dict() for d in data]
        }), 200

    @app.route(
        f'/{model.__tablename__}/<int:id>',
        methods=['GET'],
        endpoint=f'{model.__tablename__}_detail'
    )
    def get_one(id):
        data = model.query.get(id)
        if data is None:
            return jsonify({'status': 'error', 'message': f'{model.__tablename__} ID {id} tidak ditemukan.'}), 404
        return jsonify({'status': 'success', 'data': data.to_dict()}), 200

    @app.route(
        f'/{model.__tablename__}',
        methods=['POST'],
        endpoint=f'{model.__tablename__}_create'
    )
    def create_one():
        data = request.get_json()
        try:
            # Menggunakan unpacking data, pastikan kunci JSON sesuai dengan kolom Model
            new_data = model(**data) 
            db.session.add(new_data)
            db.session.commit()
            return jsonify({'status': 'success', 'message': f'{model.__tablename__} berhasil ditambahkan.', 'data': new_data.to_dict()}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'status': 'error', 'message': f'Gagal menambah {model.__tablename__}: {str(e)}'}), 500

    @app.route(
        f'/{model.__tablename__}/<int:id>',
        methods=['DELETE'],
        endpoint=f'{model.__tablename__}_delete'
    )
    def delete_one(id):
        data = model.query.get(id)
        if data is None:
            return jsonify({'status': 'error', 'message': f'{model.__tablename__} ID {id} tidak ditemukan.'}), 404
        try:
            db.session.delete(data)
            db.session.commit()
            return jsonify({'status': 'success', 'message': f'{model.__tablename__} berhasil dihapus.'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'status': 'error', 'message': f'Gagal menghapus {model.__tablename__}: {str(e)}'}), 500

# Endpoint CRUD untuk entitas pendukung (Studio, Genre, Character)
crud_resource(Studio)
crud_resource(Genre)
crud_resource(Character)


# --- CRUD API UTAMA: ANIME ---

# POST /anime (Menambah Anime Baru)
@app.route('/anime', methods=['POST'])
def add_anime():
    data = request.get_json()
    judul = data.get('judul')
    skor = data.get('skor')
    tahun_tayang = data.get('tahun_tayang')
    sinopsis = data.get('sinopsis')
    character_ids = data.get('character_ids', [])
    studio_id = data.get('studio_id')

    if not judul or not studio_id:
        return jsonify({'status': 'error', 'message': 'Judul dan studio_id wajib diisi.'}), 400

    studio = Studio.query.get(studio_id)
    if not studio:
        return jsonify({'status': 'error', 'message': f'Studio ID {studio_id} tidak ditemukan.'}), 404
    
    try:
        new_anime = Anime(
            judul=judul,
            skor=skor,
            tahun_tayang=tahun_tayang,
            sinopsis=sinopsis,
            studio_id=studio_id
        )

        # Menghubungkan Karakter (Relasi Many-to-Many)
        characters = Character.query.filter(Character.id.in_(character_ids)).all()
        new_anime.characters.extend(characters)

        db.session.add(new_anime)
        db.session.commit()

        return jsonify({
            'status': 'success',
            'message': 'Anime berhasil ditambahkan.',
            'data': new_anime.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': f'Gagal menambahkan anime: {str(e)}'}), 500

# GET /anime dan GET /anime/<id>
@app.route('/anime', methods=['GET'])
def list_anime():
    """Mengambil daftar semua anime dengan detail studio dan karakter."""
    anime_data = Anime.query.all()
    result = [a.to_dict() for a in anime_data]
    return jsonify({'status': 'success', 'data': result}), 200

@app.route('/anime/<int:id>', methods=['GET'])
def get_anime(id):
    """Mengambil detail anime berdasarkan ID."""
    anime = Anime.query.get(id)
    if anime is None:
        return jsonify({'status': 'error', 'message': f'Anime ID {id} tidak ditemukan.'}), 404
    return jsonify({'status': 'success', 'data': anime.to_dict()}), 200

# PUT /anime/<id> (Mengubah data Anime)
@app.route('/anime/<int:id>', methods=['PUT'])
def update_anime(id):
    anime = Anime.query.get(id)
    if anime is None:
        return jsonify({'status': 'error', 'message': f'Anime ID {id} tidak ditemukan.'}), 404

    data = request.get_json()
    try:
        anime.judul = data.get('judul', anime.judul)
        anime.skor = data.get('skor', anime.skor)
        anime.tahun_tayang = data.get('tahun_tayang', anime.tahun_tayang)
        anime.sinopsis = data.get('sinopsis', anime.sinopsis)
        
        if 'studio_id' in data:
            studio = Studio.query.get(data['studio_id'])
            if not studio:
                 return jsonify({'status': 'error', 'message': f"Studio ID {data['studio_id']} tidak valid"}), 400
            anime.studio_id = data['studio_id']

        if 'character_ids' in data:
            character_ids = data.get('character_ids', [])
            anime.characters.clear() # Hapus relasi lama
            characters = Character.query.filter(Character.id.in_(character_ids)).all()
            anime.characters.extend(characters) # Tambahkan relasi baru

        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Anime berhasil diperbarui.', 'data': anime.to_dict()}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': f'Gagal memperbarui anime: {str(e)}'}), 500

# DELETE /anime/<id> (Menghapus Anime)
@app.route('/anime/<int:id>', methods=['DELETE'])
def delete_anime(id):
    anime = Anime.query.get(id)
    if anime is None:
        return jsonify({'status': 'error', 'message': f'Anime ID {id} tidak ditemukan.'}), 404
    
    try:
        db.session.delete(anime)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Anime berhasil dihapus.'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': f'Gagal menghapus anime: {str(e)}'}), 500


# Inisialisasi dan Menjalankan Aplikasi
if __name__ == '__main__':
    with app.app_context():
        # Buat tabel (CREATE TABLE)
        db.create_all() 

        # Tambahkan data awal (Seed Data)
        if not Studio.query.first():
            db.session.add_all([
                Studio(nama_studio='MAPPA', negara='Jepang'),
                Studio(nama_studio='Ufotable', negara='Jepang')
            ])
            db.session.add_all([
                Genre(nama_genre='Action'),
                Genre(nama_genre='Fantasy'),
            ])
            db.session.add_all([
                Character(nama='Eren Yeager', peran_utama=True),
                Character(nama='Tanjiro Kamado', peran_utama=True),
            ])
            db.session.commit()

    app.run(debug=True)