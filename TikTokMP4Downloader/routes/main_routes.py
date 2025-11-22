from flask import Blueprint, request, jsonify, render_template, send_file
import requests, os
import database, config

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/api')
def api():
    key = request.args.get('apikey')
    link = request.args.get('link')
    mode = request.args.get('mode')

    if not database.check_api_key(key):
        return jsonify({'error':'API Key không hợp lệ hoặc hết hạn'})

    if mode in ['nowm','hd','music']:
        try:
            api_url = "https://www.tikwm.com/api/"
            payload = {"url": link, "hd": 1}
            data = requests.post(api_url, data=payload).json()
            info = data.get("data", {})
            video_nowm = info.get("play")
            video_hd   = info.get("hdplay")
            music      = info.get("music")
            if mode=='hd': url_download = video_hd
            elif mode=='music': url_download = music
            else: url_download = video_nowm
            database.update_download(link)
            return jsonify({'download': url_download})
        except Exception as e:
            return jsonify({'error':'TikTok API lỗi','detail':str(e)})
    elif mode=='mp4':
        filename = os.path.basename(link)
        filepath = os.path.join(config.STATIC_VIDEOS, filename)
        if os.path.exists(filepath):
            database.update_download(link)
            return jsonify({'download': f'/download/{filename}'})
        else:
            return jsonify({'error':'File MP4 không tồn tại trên server'})
    else:
        return jsonify({'error':'Mode không hợp lệ'})

@main_bp.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(config.STATIC_VIDEOS, filename), as_attachment=True)
