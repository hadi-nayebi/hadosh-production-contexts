"""Validate the archived stream tags for both the opening and the maps."""
from pathlib import Path
import argparse,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import Production
from media import confirm
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('opening',type=Path)
    par.add_argument('picture03',type=Path)
    args=par.parse_args()
    p=Production()
    for movie,n,profile in [(args.opening,4104,False),(args.picture03,4084,True)]:
        confirm(movie,n,p,profile)
        try:confirm(movie,n,p,not profile)
        except ValueError:print('PASS',movie.name,n,'frames, expected profile only')
        else:raise ValueError('Wrong color profile accepted')
