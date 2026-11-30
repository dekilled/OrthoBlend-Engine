#!/usr/bin/env python3
"""Describe and smoke-test the AppImage built from this checkout; no installed Orca."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
subprocess.run(['git', 'merge-base', '--is-ancestor', '8500fcdccaa10b5099ac20d252af3a7c560046f1', commit], cwd=root, check=True)
# build_appimage.sh also leaves appimagetool.AppImage in build/.
# Select the product name emitted by build_linux_image.sh, never the tool.
images = list((root / 'build').glob('OrcaSlicer_Linux_V*.AppImage'))
if len(images) != 1:
    raise SystemExit(f'Expected one built AppImage, found {len(images)}')
out = root / 'orthoblend-output'
out.mkdir(exist_ok=True)
image = out / 'OrthoBlend-Engine-linux-x64.AppImage'
shutil.copy2(images[0], image)
image.chmod(0o755)
license_file = out / 'LICENSE.txt'
shutil.copy2(root / 'LICENSE.txt', license_file)
with tempfile.TemporaryDirectory() as temporary:
    subprocess.run([str(image), '--appimage-extract'], cwd=temporary, stdout=subprocess.DEVNULL, check=True, timeout=120)
    app = Path(temporary) / 'squashfs-root' / 'AppRun'
    # A positively oriented, closed 10 mm cube. --info must actually read it.
    vertices = [(0,0,0),(10,0,0),(10,10,0),(0,10,0),(0,0,10),(10,0,10),(10,10,10),(0,10,10)]
    faces = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    mesh = Path(temporary) / 'cube.stl'
    with mesh.open('wb') as stream:
        stream.write(b'OrthoBlend engine smoke'.ljust(80,b'\0') + struct.pack('<I',len(faces)))
        for face in faces:
            a, b, c = (vertices[index] for index in face)
            u = [b[i] - a[i] for i in range(3)]
            v = [c[i] - a[i] for i in range(3)]
            normal = [u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0]]
            length = math.sqrt(sum(value*value for value in normal))
            # Real outward normals also avoid ADMesh's binary/ASCII heuristic
            # misclassifying this all-positive, integer-coordinate fixture.
            stream.write(struct.pack('<12fH',*[value/length for value in normal],*a,*b,*c,0))
    env = dict(os.environ)
    env.pop('DISPLAY', None)
    result = subprocess.run([str(app),'--info',str(mesh)], cwd=temporary, env=env, capture_output=True, text=True, timeout=60, check=False)
    # Keep native diagnostics even when the smoke test fails.
    (out / 'smoke-info.txt').write_text(result.stdout)
    (out / 'smoke-stderr.txt').write_text(result.stderr)
    shutil.copy2(mesh, out / 'smoke-cube.stl')
    print(result.stdout, flush=True)
    print(result.stderr, flush=True)
    if result.returncode:
        raise SystemExit(f'Native cube smoke test failed with exit code {result.returncode}')
    if 'number_of_facets = 12' not in result.stdout or 'volume = 1000.' not in result.stdout:
        raise SystemExit('Built engine did not return the expected cube geometry: '+result.stdout+result.stderr)
    (out / 'smoke-info.txt').write_text(result.stdout)
metadata = {
    'name': 'OrthoBlend-Engine', 'format': 2, 'platform': 'linux', 'arch': 'x64',
    'commit': commit, 'upstreamCommit': '8500fcdccaa10b5099ac20d252af3a7c560046f1',
    'protocol': 'orca-cli-v2.4.2', 'license': 'AGPL-3.0',
    'asset': image.name, 'sha256': hashlib.file_digest(image.open('rb'),'sha256').hexdigest(),
    'licenseAsset': license_file.name, 'licenseSha256': hashlib.file_digest(license_file.open('rb'),'sha256').hexdigest(),
    'source': f'https://github.com/dekilled/OrthoBlend-Engine/tree/{commit}',
}
(out / 'OrthoBlend-Engine-linux-x64.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(json.dumps(metadata,indent=2))
