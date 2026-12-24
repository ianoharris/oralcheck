import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, shape as S
W, H = 850, 1250
x = np.linspace(-8.5, 8.5, W, dtype=np.float32); z = np.linspace(-16.5, 8.5, H, dtype=np.float32)
X, Z = np.meshgrid(x, z); Y = np.full_like(X, S.CUT)
img = np.full((H, W, 3), .95, np.float32)
for f, c in [(S.gum, (.85, .5, .5)), (S.bone, (.85, .78, .6)), (S.pdl, (.7, .3, .3)), (S.dentin, (.93, .8, .5)), (S.enamel, (.8, .87, .95)), (S.pulp, (.85, .3, .25))]:
    img[f(X, Y, Z) < 0] = c
im = bpy.data.images.new("p", W, H); a = np.ones((H, W, 4), np.float32); a[..., :3] = img
im.pixels.foreach_set(a.ravel()); im.filepath_raw = sys.argv[-1]; im.file_format = "PNG"; im.save()
