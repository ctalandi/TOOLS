import numpy as npy
from netCDF4 import Dataset
import scipy.io
from scipy import interpolate
import matplotlib.pylab as plt
import xarray as xr 

### Bathy info
fid = Dataset('ETOPO1_Bed_g_gmt4_ARCTIC.nc')
#fid = Dataset('ETOPO_Arctic_10arcmin.nc')
lat_bathy = npy.squeeze(npy.array(fid.variables['y']))
lon_bathy = npy.squeeze(npy.array(fid.variables['x']))
bathy = npy.squeeze(npy.array(fid.variables['z']))
lon_bathy2d,lat_bathy2d = npy.meshgrid(lon_bathy,lat_bathy)
print("read source info")

### grid to interpolate to
fid = Dataset("CPOM_DOT.nc")
lat1d = npy.squeeze(npy.array(fid.variables["lat"]))
lon1d = npy.squeeze(npy.array(fid.variables['lon']))
lon2d = npy.tile(lon1d,(lat1d.size,1))
lat2d = npy.tile(lat1d,(lon1d.size,1)).T
#lon2d,lat2d = npy.meshgrid(lon,lat)
print("read target info")

fn = interpolate.RectBivariateSpline(lon_bathy,lat_bathy,bathy.T)
#fn = interpolate.RegularGridInterpolator((lon_bathy,lat_bathy),bathy)
#fn = interpolate.interp2d(lon_bathy,lat_bathy,bathy)
out_bathy = npy.zeros(npy.shape(lon2d))
for yn in range(0,npy.shape(out_bathy)[0]):
  print(yn)
  for xn in range(0,npy.shape(out_bathy)[1]):
    out_bathy[yn,xn] = fn(lon2d[yn,xn],lat2d[yn,xn])

plt.figure()
plt.pcolormesh(bathy)
plt.figure()
plt.pcolormesh(out_bathy) 
plt.savefig('./ETOPO1_Arctic_bathy.png')

ds_out = xr.Dataset()
ds_out['Bathy'] = (('y','x'), out_bathy )
ds_out['lon'] = (('y','x'), lon2d )
ds_out['lat'] = (('y','x'), lat2d )
ds_out.to_netcdf('./ETOPO1_on_CPOM_DOT_grid.nc')

print("saving")
npy.savez('ETOPO1_on_CPOM_DOT_grid.npz',bathy=out_bathy,lon=lon2d,lat=lat2d)
