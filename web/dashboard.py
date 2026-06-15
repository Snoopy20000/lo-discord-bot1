from flask import Flask, render_template, jsonify, request
import sqlite3
import os
from config import Config
from datetime import datetime

def create_app():
    app = Flask(__name__, template_folder='web/templates', static_folder='web/static')
    app.secret_key = Config.WEB_SECRET

    def get_db():
        conn = sqlite3.connect(Config.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @app.route('/')
    def index():
        return render_template('dashboard.html', title=Config.DASHBOARD_TITLE)

    @app.route('/api/stats')
    def api_stats():
        db = get_db()

        total_money = db.execute("SELECT SUM(balance + bank) FROM economy").fetchone()[0] or 0
        total_users = db.execute("SELECT COUNT(*) FROM economy").fetchone()[0]
        total_levels = db.execute("SELECT SUM(level) FROM levels").fetchone()[0] or 0
        total_messages = db.execute("SELECT SUM(messages) FROM levels").fetchone()[0] or 0
        total_commands = db.execute("SELECT COUNT(*) FROM command_logs").fetchone()[0]
        total_mod_actions = db.execute("SELECT COUNT(*) FROM moderation_logs").fetchone()[0]

        db.close()

        return jsonify({
            'total_money': total_money,
            'total_users': total_users,
            'total_levels': total_levels,
            'total_messages': total_messages,
            'total_commands': total_commands,
            'total_mod_actions': total_mod_actions
        })

    @app.route('/api/economy')
    def api_economy():
        db = get_db()
        rows = db.execute(
            "SELECT user_id, balance, bank, balance + bank as total FROM economy ORDER BY total DESC LIMIT 20"
        ).fetchall()
        db.close()

        return jsonify([{
            'user_id': row['user_id'],
            'balance': row['balance'],
            'bank': row['bank'],
            'total': row['total']
        } for row in rows])

    @app.route('/api/levels')
    def api_levels():
        db = get_db()
        rows = db.execute(
            "SELECT user_id, level, xp, messages FROM levels ORDER BY level DESC, xp DESC LIMIT 20"
        ).fetchall()
        db.close()

        return jsonify([{
            'user_id': row['user_id'],
            'level': row['level'],
            'xp': row['xp'],
            'messages': row['messages']
        } for row in rows])

    @app.route('/api/commands')
    def api_commands():
        db = get_db()
        rows = db.execute(
            "SELECT timestamp, username, command, args, success FROM command_logs ORDER BY id DESC LIMIT 50"
        ).fetchall()
        db.close()

        return jsonify([{
            'timestamp': row['timestamp'],
            'username': row['username'],
            'command': row['command'],
            'args': row['args'],
            'success': bool(row['success'])
        } for row in rows])

    @app.route('/api/moderation')
    def api_moderation():
        db = get_db()
        rows = db.execute(
            "SELECT timestamp, moderator_name, action, target_name, reason FROM moderation_logs ORDER BY id DESC LIMIT 50"
        ).fetchall()
        db.close()

        return jsonify([{
            'timestamp': row['timestamp'],
            'moderator': row['moderator_name'],
            'action': row['action'],
            'target': row['target_name'],
            'reason': row['reason']
        } for row in rows])

    @app.route('/api/welcome/<int:guild_id>')
    def api_welcome(guild_id):
        db = get_db()
        row = db.execute(
            "SELECT * FROM welcome_settings WHERE guild_id = ?", (guild_id,)
        ).fetchone()
        db.close()

        if row:
            return jsonify({
                'guild_id': row['guild_id'],
                'welcome_channel_id': row['welcome_channel_id'],
                'welcome_message': row['welcome_message'],
                'leave_message': row['leave_message'],
                'autorole_id': row['autorole_id'],
                'enabled': bool(row['enabled'])
            })
        return jsonify({'error': 'No settings found'})

    @app.route('/api/welcome/<int:guild_id>', methods=['POST'])
    def api_update_welcome(guild_id):
        data = request.json
        db = get_db()
        db.execute(
            """INSERT INTO welcome_settings (guild_id, welcome_channel_id, welcome_message, leave_message, autorole_id, enabled)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET
            welcome_channel_id = COALESCE(?, welcome_channel_id),
            welcome_message = COALESCE(?, welcome_message),
            leave_message = COALESCE(?, leave_message),
            autorole_id = COALESCE(?, autorole_id),
            enabled = COALESCE(?, enabled)""",
            (guild_id, data.get('welcome_channel_id'), data.get('welcome_message'),
             data.get('leave_message'), data.get('autorole_id'), data.get('enabled', 1),
             data.get('welcome_channel_id'), data.get('welcome_message'),
             data.get('leave_message'), data.get('autorole_id'), data.get('enabled', 1))
        )
        db.commit()
        db.close()
        return jsonify({'success': True})

    return app
