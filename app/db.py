import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

from app import config


class Database:
    def __init__(self, db_path=None):
        self.db_path = db_path or config.DATABASE
        self.init_db()
        self.ensure_admin_exists()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        return conn

    def init_db(self):
        with self.connect() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('admin', 'teacher'))
                );
                CREATE TABLE IF NOT EXISTS classes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                );
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
                    full_name TEXT NOT NULL,
                    UNIQUE (class_id, full_name)
                );
                CREATE TABLE IF NOT EXISTS days (
                    date TEXT PRIMARY KEY,
                    working INTEGER NOT NULL DEFAULT 1,
                    hours INTEGER NOT NULL DEFAULT 6
                );
                CREATE TABLE IF NOT EXISTS attendance (
                    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    date TEXT NOT NULL,
                    hours INTEGER NOT NULL DEFAULT 0,
                    UNIQUE (student_id, date)
                );
            ''')

    def ensure_admin_exists(self):
        with self.connect() as conn:
            count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
            if count == 0:
                conn.execute(
                    'INSERT INTO users (login, password, name, role) VALUES (?, ?, ?, ?)',
                    (config.ADMIN_LOGIN, generate_password_hash(config.ADMIN_PASSWORD),
                     config.ADMIN_NAME, 'admin')
                )
                conn.commit()

    def verify_password(self, login, password):
        user = self.get_user_by_login(login)
        return user is not None and check_password_hash(user['password'], password)

    def create_user(self, login, password, name):
        try:
            with self.connect() as conn:
                cur = conn.execute(
                    'INSERT INTO users (login, password, name, role) VALUES (?, ?, ?, ?)',
                    (login, generate_password_hash(password), name, 'teacher')
                )
                conn.commit()
                return cur.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get_user_by_login(self, login):
        with self.connect() as conn:
            row = conn.execute('SELECT * FROM users WHERE login = ?', (login,)).fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id):
        with self.connect() as conn:
            row = conn.execute('SELECT id, login, name, role FROM users WHERE id = ?', (user_id,)).fetchone()
            return dict(row) if row else None

    def get_all_users(self):
        with self.connect() as conn:
            rows = conn.execute('SELECT id, login, name, role FROM users ORDER BY id').fetchall()
            return [dict(row) for row in rows]

    def update_password(self, user_id, new_password):
        with self.connect() as conn:
            cur = conn.execute('UPDATE users SET password = ? WHERE id = ?',
                               (generate_password_hash(new_password), user_id))
            conn.commit()
            return cur.rowcount > 0

    def update_name(self, user_id, name):
        with self.connect() as conn:
            cur = conn.execute('UPDATE users SET name = ? WHERE id = ?', (name, user_id))
            conn.commit()
            return cur.rowcount > 0

    def delete_user(self, user_id):
        with self.connect() as conn:
            row = conn.execute('SELECT role FROM users WHERE id = ?', (user_id,)).fetchone()
            if not row or row['role'] == 'admin':
                return False
            cur = conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            return cur.rowcount > 0

    def add_class(self, name):
        try:
            with self.connect() as conn:
                cur = conn.execute('INSERT INTO classes (name) VALUES (?)', (name,))
                conn.commit()
                return cur.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get_all_classes(self):
        with self.connect() as conn:
            rows = conn.execute('''
                SELECT c.id, c.name, COUNT(s.id) AS student_count
                FROM classes c LEFT JOIN students s ON s.class_id = c.id
                GROUP BY c.id ORDER BY c.name
            ''').fetchall()
            return [dict(row) for row in rows]

    def get_class_by_id(self, class_id):
        with self.connect() as conn:
            row = conn.execute('SELECT id, name FROM classes WHERE id = ?', (class_id,)).fetchone()
            return dict(row) if row else None

    def rename_class(self, class_id, name):
        try:
            with self.connect() as conn:
                cur = conn.execute('UPDATE classes SET name = ? WHERE id = ?', (name, class_id))
                conn.commit()
                return cur.rowcount > 0
        except sqlite3.IntegrityError:
            return False

    def delete_class(self, class_id):
        with self.connect() as conn:
            cur = conn.execute('DELETE FROM classes WHERE id = ?', (class_id,))
            conn.commit()
            return cur.rowcount > 0

    def add_student(self, class_id, full_name):
        try:
            with self.connect() as conn:
                cur = conn.execute('INSERT INTO students (class_id, full_name) VALUES (?, ?)',
                                   (class_id, full_name))
                conn.commit()
                return cur.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get_students_by_class(self, class_id):
        with self.connect() as conn:
            rows = conn.execute(
                'SELECT id, class_id, full_name FROM students WHERE class_id = ? ORDER BY full_name',
                (class_id,)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_student_by_id(self, student_id):
        with self.connect() as conn:
            row = conn.execute('SELECT id, class_id, full_name FROM students WHERE id = ?',
                               (student_id,)).fetchone()
            return dict(row) if row else None

    def rename_student(self, student_id, full_name):
        try:
            with self.connect() as conn:
                cur = conn.execute('UPDATE students SET full_name = ? WHERE id = ?',
                                   (full_name, student_id))
                conn.commit()
                return cur.rowcount > 0
        except sqlite3.IntegrityError:
            return False

    def delete_student(self, student_id):
        with self.connect() as conn:
            cur = conn.execute('DELETE FROM students WHERE id = ?', (student_id,))
            conn.commit()
            return cur.rowcount > 0

    def ensure_days_for_month(self, year, month):
        from calendar import monthrange
        from datetime import date
        with self.connect() as conn:
            for day_num in range(1, monthrange(year, month)[1] + 1):
                current = date(year, month, day_num)
                working = 0 if current.weekday() == 6 else 1
                hours = 0 if not working else config.DEFAULT_DAY_HOURS
                conn.execute(
                    'INSERT OR IGNORE INTO days (date, working, hours) VALUES (?, ?, ?)',
                    (current.isoformat(), working, hours)
                )
            conn.commit()

    def get_days_for_month(self, year, month):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT date, working, hours FROM days "
                "WHERE date LIKE ? ORDER BY date",
                (f'{year}-{month:02d}-%',)
            ).fetchall()
            return [dict(row) for row in rows]

    def set_day_working(self, day_date, working):
        working = 1 if working else 0
        with self.connect() as conn:
            cur = conn.execute('UPDATE days SET working = ?, hours = ? WHERE date = ?',
                               (working, config.DEFAULT_DAY_HOURS if working else 0, day_date))
            if not working:
                conn.execute('DELETE FROM attendance WHERE date = ?', (day_date,))
            conn.commit()
            return cur.rowcount > 0

    def set_attendance_hours(self, student_id, day_date, hours):
        hours = max(0, min(config.MAX_ATTENDANCE_HOURS, int(hours)))
        with self.connect() as conn:
            if hours == 0:
                conn.execute('DELETE FROM attendance WHERE student_id = ? AND date = ?',
                             (student_id, day_date))
            else:
                conn.execute(
                    'INSERT INTO attendance (student_id, date, hours) VALUES (?, ?, ?) '
                    'ON CONFLICT (student_id, date) DO UPDATE SET hours = excluded.hours',
                    (student_id, day_date, hours)
                )
            conn.commit()

    def get_attendance_map(self, year, month):
        with self.connect() as conn:
            rows = conn.execute(
                'SELECT student_id, date, hours FROM attendance WHERE date LIKE ?',
                (f'{year}-{month:02d}-%',)
            ).fetchall()
            return {(row['student_id'], row['date']): row['hours'] for row in rows}

    def get_summary(self, year, month, class_id=None):
        query = '''
            SELECT s.id AS student_id, s.full_name, c.name AS class_name,
                   COALESCE(SUM(a.hours), 0) AS total_hours
            FROM students s
            JOIN classes c ON c.id = s.class_id
            LEFT JOIN attendance a ON a.student_id = s.id AND a.date LIKE ?
        '''
        params = [f'{year}-{month:02d}-%']
        if class_id:
            query += ' WHERE s.class_id = ?'
            params.append(class_id)
        query += ' GROUP BY s.id ORDER BY c.name, s.full_name'
        with self.connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]


db = Database()
