import numpy as npy
import matplotlib.pyplot as plt
import sys
import time
import os
import datetime
from netCDF4 import Dataset,num2date,date2num
import gyre_functions as gf

import pandas as pd
######################### IMPORTANT NOTES ######################
# This script assumes depth values are greater than zero. Be sure to multiply the depth array be -1 if this is the opposite!
# This script assumes -180 < longitude < 180. If it goes from 0-360, be sure to adjust for this!
# This script needs four input variables: SSH, latitude, longitude, and depth. All are required in netcdf format
# Parts that need to be edited or verified by the user can be found by #TOEDIT
######################### IMPORTANT NOTES ######################

######################### COMPUTATION SETTINGS #################
### Choose time to plot
s_year = 2003 #TOEDIT
e_year = 2014 #TOEDIT

timetype = 'monthly'; #TOEDIT ### Used in names
 
## This is the increment that will be iterated on for identifying closed contours
## smaller value = smaller increments, so takes longer, but less likely to miss small variations in contour edges so better for higher resolutions
increment_in = 0.15; incstr = '15cm' #TOEDIT

### locations to save outputs
model_name = 'TEST' #TOEDIT
outdir = './nc_outputs/'     #TOEDIT
figdir = './fig_outputs/'     #TOEDIT

plot_output = 1 # Set this to 1 for plotting a very basic map with BG contour. 0 if not

## Function to read in separate SSH files
def get_file_name(year,month):

    ## If SSH fields are in different files, edit this function. If not, edit line further down in loop
    ## This function returns the SSH file for a given year and month
    ## It is used in the script when looping over files, so needs to be updated
    
    #fname = fdir_monthly+'/Full_DOT_data_Arco_'+str(year)+'_'+str(month).zfill(2)+'.nc' #TOEDIT
    fname = fdir_monthly+'/CPOM_DOT.nc'
    if os.path.isfile(fname):
        print(fname+" exists")
    else:
        print(fname+" does not exist")

    new_time = pd.date_range(start='2003-01',end='2014-12',freq='MS')+ pd.DateOffset(days=14)
    time_in_file_r = Dataset(fname).variables["time"]
    time_in_file_units = "YYYYMM" #Dataset(fname).variables["Time_dimension"]
    #time_in_file_units = "Days since 2000-01-01" #Dataset(fname).variables["Time_dimension"]
    time_in_file = num2date(time_in_file_r,time_in_file_units)
    indout = npy.nan
    for nn in range(0,len(time_in_file)):
        if (time_in_file[nn].year == year):
            if (time_in_file[nn].month == month):
                indout = nn
    
    return fname,indout

### set up locations of files to read - will vary depending on model
#TOEDIT BELOW
fdir_monthly = './'                           ## The location for the files with SSH 
thisvar = 'DOT'                                ## This is the variable name of SSH in the model
ddir = './'                                   ## The location for the file with bathymetry information
depthfile = 'ETOPO1_on_CPOM_DOT_grid.npz'                              ## The file containing bathymetry
depthvar = 'bathy'; depth_sign=1                               ## This is the variable name of bathymetry
latlondir = ddir;                             ## This is the location of latitude and longitude
latlonfile = depthfile;                             ## This is the file containing latitude and longitude
latvar = 'lat'; lonvar = 'lon'                    ## Variable names for latitude and longitude
gdir = "./";					## Location of file with grid area info
#gridfile,indx = get_file_name(2010,9)                       ## Name of file with grid info
##########

if depthfile[-3::] == "npz":
  lat = npy.squeeze(npy.array(npy.load(latlondir+latlonfile)[latvar])) 
  lon = npy.squeeze(npy.array(npy.load(latlondir+latlonfile)[lonvar]))
  depth = depth_sign*npy.squeeze(npy.array(npy.load(ddir+depthfile)[depthvar])) 
else:
  lat = npy.squeeze(npy.array(Dataset(latlondir+latlonfile).variables[latvar])) 
  lon = npy.squeeze(npy.array(Dataset(latlondir+latlonfile).variables[lonvar]))
  depth = depth_sign*npy.squeeze(npy.array(Dataset(ddir+depthfile).variables[depthvar]))
land_mask = npy.zeros(npy.shape(lon))
land_mask[depth>0.] = 1 #TOEDIT ## This line should be modified so that it sets all land values to 1. Dependent on depth field/whether a land mask is already available
land_mask[npy.abs(depth)>1e6] = 1 #TOEDIT ## This line should be modified so that it sets all land values to 1. Dependent on depth field/whether a land mask is already available
depth[land_mask==1] = 0 
depth = -1*depth

print('@@@@@@@@@@@@@@@@')
print(npy.min(depth))
print(npy.max(depth))
plt.pcolormesh(depth, vmin=0, vmax=4000, cmap='Spectral_r')
plt.savefig('./bathy.png')

#xdist = npy.squeeze(npy.array(Dataset(gridfile).variables["xdist"]))
#ydist = npy.squeeze(npy.array(Dataset(gridfile).variables["ydist"]))
xdist = npy.zeros((87,480))+25e+3
ydist = npy.zeros((87,480))+25e+3
grid_area = xdist*ydist
# e1t = npy.squeeze(npy.array(Dataset(gdir+gridfile).variables["e1t"]))
# e2t = npy.squeeze(npy.array(Dataset(gdir+gridfile).variables["e2t"]))
# grid_area = e1t*e2t
######################### COMPUTATION SETTINGS DONE ############


##########################################################################
####Now loop to get gyre from different times

for c_year in range(s_year,e_year+1):
    
    for thism in range(0,12):
                
        incr = increment_in*1
 
        if timetype == 'monthly':
            timestr = 'y'+str(c_year)+'m'+str(thism+1).zfill(2) 
        elif timetype == 'yearly':
            timestr = 'y'+str(c_year)
        outname = outdir + 'BeaufortGyre_'+model_name+'_inc'+incstr+'_'+timetype+'_'+str(s_year)+'-'+str(e_year) ## TOEDIT
        print('------- OUTNAME IS '+outname)

        #thisfile,ind = get_file_name(c_year,thism+1)
        thisfile = './CPOM_DOT.nc'
        ind = (c_year-s_year)*12+thism
        
        print('about to start: will use ind '+str(ind))

        if os.path.isfile(thisfile):
            
          print('starting')
          f_id = Dataset(thisfile)
          print('file '+thisfile)
          
          if npy.isnan(ind) == 0:  
            ssh_raw = npy.squeeze(npy.array(f_id.variables[thisvar][:,:,ind])) ## if this has a time dimension, must modify this bit! It assumes a 2D variable
            print('ssh_raw.shape', ssh_raw.shape)
            ssh_raw[depth==0] = npy.nan
                
            start_time = time.time()
            [msk,lonmsk,latmsk,maxmsk]=gf.BG_compute(lon,lat,ssh_raw,depth,'SSH',incr,timestr,outname,[c_year,thism+1,15],grid_area,do_npz=0)
            print('saved '+outname+'...'+timestr)
            print(time.time() - start_time)

            if plot_output:
                ### plot to check quickly (no projection)
                plt.figure()
                px = plt.pcolormesh(ssh_raw,vmin=-1,vmax=0,cmap='RdYlBu_r')
                plt.colorbar(px)
                if npy.nansum(msk) > 0:
                    msk_plot = msk*1
                    msk_plot[npy.isnan(msk)] = 0
                    plt.contour(msk_plot,colors='k')
                [r,c] = npy.nonzero(msk*ssh_raw==npy.nanmax(msk*ssh_raw))
                plt.plot(c,r,'k*')
                plt.contour(depth,[0,500,1000,1500,2000],colors='0.5',linewidths=0.5)
                plt.title(timestr)

                plt.savefig(figdir+'BG_from_'+model_name+'_'+timestr+'.png',bbox_inches='tight',dpi=100) #TOEDIT
                plt.close()

        ssh_raw = []
