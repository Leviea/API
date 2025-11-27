class Config:
    # Ganti dengan kredensial database Anda
    # Default to local MySQL; adjust credentials/host as needed.
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost/db_anime'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'kunci-rahasia-api-anime'