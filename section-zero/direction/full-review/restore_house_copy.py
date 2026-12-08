"""Restore the aligned archive's house copy across the whole move."""
from pathlib import Path
import cv2 as cv
import approved_direction as edit
import focused_review as film

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'Section-Zero-Direction-Restored-Clean.mp4'
TARGET=ROOT/'Section-Zero-Direction-Restored-House.mp4'
ARCHIVE=ROOT/'language-review/house-copy-reference.mp4'
OFFSET=9238
FIRST,LAST=12169,12850

def copy_handler():
    donor=cv.VideoCapture(str(ARCHIVE))
    if not donor.isOpened() or not donor.set(cv.CAP_PROP_POS_FRAMES,FIRST-OFFSET):
        raise RuntimeError('Unable to seek to the aligned house-copy archive')
    next_frame=FIRST
    def frame(im,t):
        nonlocal next_frame
        j=round(t*30)
        if not FIRST<=j<LAST:
            return im
        assert j==next_frame
        ok, archived=donor.read()
        assert ok and archived.shape==im.shape
        next_frame+=1
        if next_frame==LAST:
            donor.release()
        # The donor scene already has its own registered entrance and exit.
        alpha=film.smooth(j,FIRST,FIRST+13)*(1-film.smooth(j,LAST-16,LAST-1))
        return cv.addWeighted(im,1-alpha,archived,alpha,0) if alpha<1 else archived
    return frame

def main():
    edit.MASTER,edit.TARGET=MASTER,TARGET
    edit.apply_patches([(FIRST/30,LAST/30,copy_handler)],stem='restored-house')

if __name__=='__main__':
    main()
