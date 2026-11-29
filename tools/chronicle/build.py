"""연대기 자료를 열쇠 말로 잠근다.

쓰는 법: python3 build.py <원본 chronicle.json> <열쇠 말> [내보낼 곳]
원본은 공개 저장소에 올리지 않는다 (프로젝트 문서 story/chronicle-data 에 둔다).
잠근 결과 kr/chronicle/data.json 만 올린다.

방식: PBKDF2 (SHA-256, 31만 번) 로 열쇠 말에서 키를 만들고 AES-GCM 256 으로 잠근다.
브라우저는 같은 방식으로 WebCrypto 에서 푼다. 열쇠 말이 없으면 자료를 읽을 수 없다.
"""
import base64, json, os, sys, unicodedata
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 310000


def main():
    src, word = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(__file__), '..', '..', 'kr', 'chronicle', 'data.json')
    word = unicodedata.normalize('NFC', word.strip())
    plain = json.dumps(json.load(open(src, encoding='utf-8')), ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(word.encode('utf-8'))
    ct = AESGCM(key).encrypt(iv, plain, None)
    b = lambda x: base64.b64encode(x).decode()
    json.dump({'v': 1, 'iter': ITER, 'salt': b(salt), 'iv': b(iv), 'ct': b(ct)}, open(out, 'w'), separators=(',', ':'))
    print('잠금 완료', out, len(ct), 'bytes')


if __name__ == '__main__':
    main()
