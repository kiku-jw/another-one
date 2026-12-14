"""Change either actor or make a rehearsal copy. The video stream stays untouched."""
from pathlib import Path
import argparse
import json
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from finish import optional_captions

STEMS = Path(__file__).resolve().parents[1] / 'audio' / 'dubbing'
SR = 48000
LENGTH = 44 * SR

def track(path):
    signal, rate = sf.read(path, always_2d=True)
    if rate != SR or signal.shape not in [(LENGTH, 1), (LENGTH, 2)] or not np.isfinite(signal).all():
        raise ValueError(f'{path} — нужен WAV 44 секунды, 48 кГц, один или два канала')
    return signal

def performance(lina='original', tim='original'):
    result = track(STEMS / 'Music-and-effects.wav')
    for name, role in (('Lina', lina), ('Tim', tim)):
        if role != 'mute':
            result += track(STEMS / (name + '.wav') if role == 'original' else Path(role))
    peak = np.max(np.abs(result))
    if peak > .85:
        result *= .85 / peak
    return result

def inspect(path):
    res = subprocess.check_output(['ffprobe', '-v', 'error', '-of', 'json', '-show_streams', str(path)])
    return json.loads(res)['streams']

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('film', type=Path, help='Another-One.mp4')
    cli.add_argument('output', type=Path, help='New .mp4, must not exist')
    for name in ('lina', 'tim'):
        cli.add_argument('--' + name, default='original', help='original | mute | replacement.wav')
    args = cli.parse_args()
    output = args.output.absolute()
    if output.suffix.lower() != '.mp4' or output.exists():
        cli.error('Укажите новое имя MP4. Существующий файл сохранён без изменений.')
    streams = inspect(args.film)
    if ([s['codec_name'] for s in streams] != ['h264', 'aac', 'mov_text']
            or abs(float(streams[0]['duration']) - 44) > .01):
        cli.error('Нужен исходный MP4 фильма «Ещё одну?» со встроенными субтитрами.')
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'mix.wav'
        sf.write(wav, performance(args.lina, args.tim), SR, subtype='PCM_24')
        subprocess.run(['ffmpeg','-nostdin','-n','-loglevel','error','-i',str(args.film),'-i',str(wav),
            '-map','0:v:0','-map','1:a:0','-map','0:s:0','-c:v','copy','-c:s','copy',
            '-c:a','aac','-b:a','320k','-metadata:s:a:0','language=rus',
            '-disposition:s:0','0','-movflags','+faststart',str(output)], check=True)
    optional_captions(output)
    final = inspect(output)
    assert final[0]['nb_frames'] == streams[0]['nb_frames']
    assert abs(float(final[1]['duration']) - 44) < .02
    assert final[2]['disposition']['default'] == 0
    print('Готово', output.name)

if __name__ == '__main__':
    main()
