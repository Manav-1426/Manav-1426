"""Render a contribution city from GitHub's public contribution calendar."""
import json, math, os, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

USER = 'Manav-1426'
ROOT = Path(__file__).resolve().parent.parent
QUERY = '{ user(login: "Manav-1426") { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'

def calendar():
    if len(sys.argv) > 1:
        return json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    request = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':QUERY}).encode(), headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'], 'Content-Type':'application/json', 'User-Agent':'manav-profile-city'})
    with urllib.request.urlopen(request, timeout=40) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise RuntimeError(str(payload['errors']))
    return payload['data']['user']['contributionsCollection']['contributionCalendar']

def font(size, bold=False):
    for file in (('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), ('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf')):
        if Path(file).exists(): return ImageFont.truetype(file,size)
    return ImageFont.load_default()

def render(data, frame):
    image = Image.new('RGB',(1200,480),'#08141e'); d=ImageDraw.Draw(image)
    d.rectangle((24,22,1176,457),outline='#29434a',width=2)
    d.text((50,45),'MANAV KANSAGARA',font=font(36,True),fill='#f5f1df')
    d.text((53,96),'A YEAR IN CODE  /  CONTRIBUTION CITY',font=font(14,True),fill='#8bd8c8')
    d.text((937,55),'LIVE FROM GITHUB',font=font(13,True),fill='#eebf72')
    d.line((50,130,1150,130),fill='#29434a',width=2)
    weeks=data['weeks']; total=data['totalContributions']
    # A genuine isometric grid; each day is a block and activity determines its height.
    for wi,week in enumerate(weeks):
        for di,day in enumerate(week['contributionDays']):
            count=day['contributionCount']; x=116+wi*17+di*9; y=260+di*10-wi*1.2
            h=4 if count==0 else min(112,16+int(23*math.log2(count+1)))
            left=(x,y); right=(x+14,y-5); bottom=(x+23,y); back=(x+9,y+5)
            d.polygon([(back[0],back[1]-h),(bottom[0],bottom[1]-h),bottom,back],fill='#183e50' if count==0 else '#32746f')
            d.polygon([(left[0],left[1]-h),(back[0],back[1]-h),back,left],fill='#102d3c' if count==0 else '#24535b')
            d.polygon([(left[0],left[1]-h),(right[0],right[1]-h),(bottom[0],bottom[1]-h),(back[0],back[1]-h)],fill='#255060' if count==0 else '#e5b76f')
            if count and ((wi*7+di+frame//2)%9 < 4):
                d.line((x+12,y-h+10,x+12,y-4),fill='#f9dc9f',width=1)
    d.line((50,390,1150,390),fill='#29434a',width=2)
    d.text((53,409),f'{total:03d} CONTRIBUTIONS  /  LAST YEAR',font=font(16,True),fill='#f3dfb0')
    d.text((850,410),'EACH BLOCK = ONE DAY',font=font(13),fill='#92a9a6')
    return image

def main():
    data=calendar()
    if not data.get('weeks') or 'totalContributions' not in data: raise ValueError('Missing contribution data')
    frames=[render(data,i) for i in range(16)]
    out=ROOT/'assets'; out.mkdir(exist_ok=True)
    frames[0].save(out/'contribution-city.png',optimize=True)
    frames[0].save(out/'contribution-city.gif',save_all=True,append_images=frames[1:],duration=180,loop=0,optimize=True,disposal=2)
    print(f"Rendered {len(data['weeks'])} weeks, {data['totalContributions']} contributions")

if __name__ == '__main__': main()
