# -*- coding: utf-8 -*-
"""
repack_apk.py —— 把本地 uni-app 构建产物替换进云打包出来的 APK。

云打包只负责壳（AndroidManifest / resources / 5+ runtime），我们改的 JS/CSS 全在
assets/apps/<appid>/www/ 下，因此只需替换 app-service.js 与页面样式，其余条目原样搬。
替换后必须重新签名：先 zipalign，再 apksigner（v1+v2+v3）。
"""
import os
import shutil
import subprocess
import sys
import zipfile

P = r'C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/LampVoltCalib'
SRC_APK = os.path.join(P, 'unpackage/release/apk/__UNI__64012CE__〉〇〉」〈〈〈〉〈〇《』〇「.apk')
DIST = os.path.join(P, 'dist')
WORK = os.path.join(P, '_repack')
KEYSTORE = os.path.join(P, '_sign/lampvolt.jks')
KS_PASS = 'lampvolt2026'
ALIAS = 'lampvolt'
JAVA = r'D:/HBuilderX/plugins/amazon-corretto/bin/java.exe'
KEYTOOL = r'D:/HBuilderX/plugins/amazon-corretto/bin/keytool.exe'
APKSIGNER = r'D:/HBuilderX/plugins/app-safe-pack/apksigner.jar'
ZIPALIGN = r'D:/HBuilderX/plugins/app-safe-pack/zipalign/zipalign.exe'

APPID_DIR = 'assets/apps/__UNI__64012CE/www/'
# 需要替换的条目：dist 内相对路径 -> apk 内路径
REPLACE = ['app-service.js', 'app.css', 'pages/index/index.css', 'pages/principle/principle.css']
DROP_PREFIX = 'META-INF/'
DROP_EXT = ('.SF', '.RSA', '.DSA', '.MF')

VERSION_NAME = '1.1.0'
VERSION_CODE = '110'


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', **kw)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def main():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.dirname(KEYSTORE), exist_ok=True)

    unsigned = os.path.join(WORK, 'unsigned.apk')
    zin = zipfile.ZipFile(SRC_APK)
    names = zin.namelist()
    replaced, dropped = [], []

    with zipfile.ZipFile(unsigned, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            n = info.filename
            if n.startswith(DROP_PREFIX) and n.upper().endswith(DROP_EXT):
                dropped.append(n)
                continue
            data = zin.read(n)
            rel = n[len(APPID_DIR):] if n.startswith(APPID_DIR) else None
            if rel in REPLACE:
                src = os.path.join(DIST, rel)
                data = open(src, 'rb').read()
                replaced.append(rel)
            elif rel == 'manifest.json':
                import json
                m = json.loads(data.decode('utf-8'))
                m['version'] = {'code': VERSION_CODE, 'name': VERSION_NAME}
                data = json.dumps(m, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
                replaced.append('manifest.json(version)')
            zi = zipfile.ZipInfo(n, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.create_system = info.create_system
            zout.writestr(zi, data)
    zin.close()

    print('replaced:', replaced)
    print('dropped:', dropped)

    aligned = os.path.join(WORK, 'aligned.apk')
    code, out = run([ZIPALIGN, '-p', '-f', '4', unsigned, aligned])
    if code != 0:
        print('zipalign failed:', out)
        return 1

    if not os.path.exists(KEYSTORE):
        code, out = run([
            KEYTOOL, '-genkeypair', '-v',
            '-keystore', KEYSTORE, '-alias', ALIAS,
            '-keyalg', 'RSA', '-keysize', '2048', '-validity', '36500',
            '-storepass', KS_PASS, '-keypass', KS_PASS,
            '-dname', 'CN=LampVolt, OU=EE, O=DU, L=Changchun, ST=Jilin, C=CN',
        ])
        print('keystore:', 'created' if code == 0 else out)

    signed = os.path.join(P, 'release/灯压校准_v%s.apk' % VERSION_NAME)
    os.makedirs(os.path.dirname(signed), exist_ok=True)
    if os.path.exists(signed):
        os.remove(signed)
    code, out = run([
        JAVA, '-jar', APKSIGNER, 'sign',
        '--ks', KEYSTORE, '--ks-key-alias', ALIAS,
        '--ks-pass', 'pass:' + KS_PASS, '--key-pass', 'pass:' + KS_PASS,
        '--min-sdk-version', '21', '--max-sdk-version', '34',
        '--out', signed, aligned,
    ])
    print('sign rc=%d' % code)
    if out.strip():
        print(out.strip()[:1500])
    if code != 0:
        return 1

    code, out = run([JAVA, '-jar', APKSIGNER, 'verify', '--verbose', '--print-certs', signed])
    print('verify rc=%d' % code)
    print(out.strip()[:1500])
    print('APK:', signed, os.path.getsize(signed) // 1024, 'KB')
    return 0 if code == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
