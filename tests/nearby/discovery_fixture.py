import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
trip = "00000000-0000-4000-8000-000000000001"

def discovery_app(city, lat, lon, country):
    """Use the real index entry point and marker callback with a recording MapLibre adapter."""
    src=(here.parents[1]/'index.html').read_text()
    src=re.sub(r'^import .*?;\n|^const SUPABASE_.*?;\n','',src,flags=re.M)
    src=src.replace('const supabase=createClient(SUPABASE_URL,SUPABASE_KEY);', """
const SUPABASE_URL=location.origin,SUPABASE_KEY='fixture';
const supabase={auth:{getSession:async()=>({data:{session:{access_token:'fixture'}}})},
 from:()=>({select(){return this},eq(){return this},order(){return this},range:async()=>({data:[]})})};
""")
    stop=dict(id='dest',name=city,latitude=lat,longitude=lon,country_code=country)
    return src.replace('\ninit();', """
window.maplibregl={Marker:class{
 constructor({element}){this.el=element}
 setLngLat(point){this.el.dataset.position=JSON.stringify(point);return this}
 addTo(){document.getElementById('map').append(this.el);return this}
 remove(){this.el.remove()}
}};
state.map={easeTo:opts=>window.focusPoint=opts.center};
state.user={id:'test'};state.trip={id:'"""+trip+"""'};state.stops=["""+json.dumps(stop)+"""];
nearbyDiscovery.contextChanged();
for(let e=$('nearbyOpenBtn');e;e=e.parentElement){e.classList.remove('hidden');e.style.display='block'}
""")
