"""Bilyard hisobchi rolik ovozi (Madina) — mahalliy: python bilyard_tts.py <chiqish papka>"""
import asyncio, json, os, sys
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
items = json.load(open(os.path.join(HERE, '..', 'tts', 'bilyard.json'), encoding='utf-8'))


async def main():
    for it in items:
        txt = it['text'].replace('ʻ', "'").replace('ʼ', "'")
        for attempt in range(5):
            try:
                c = edge_tts.Communicate(txt, 'uz-UZ-MadinaNeural', rate='+0%')
                await c.save(os.path.join(OUT, it['id'] + '.mp3'))
                break
            except Exception as e:  # xizmat ba'zan javob bermaydi
                print(it['id'], 'qayta', attempt + 1, e)
                await asyncio.sleep(4 * (attempt + 1))
        print(it['id'], 'ok')

asyncio.run(main())
