# %% 2.1 Tasks/ Subsection 3

import warnings
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
from cartopy import crs as ccrs, feature as cfeature




def plot_global_map(variable, resolution, projection):

    
# Load the dataset NOTE:Change the path to where your datasets is stored                    <<<<----------------
    dataset=f"D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/p{resolution}_degree_glacier_{variable}.nc"
    ds=xr.open_dataset(dataset)



# If Condition to choose the desire projection (1- SouthPolarStereo 2-NorthPolarStereo 3-Mercator 4-Mollweide  respectively..)
# Cartopy provides multiple projections and features
    if projection=="SouthPolarStereo":
        fig= plt.figure(figsize=(3, 3))          # Define a figure object
        proj= ccrs.SouthPolarStereo()            # Define a projection object and store the definition of the map projection to use it later on
    elif projection=="NorthPolarStereo":
        fig= plt.figure(figsize=(3, 3))
        proj= ccrs.NorthPolarStereo()
    elif projection=="Mercator":
        fig= plt.figure(figsize=(3.50907018473, 3))
        proj= ccrs.Mercator()
    else:  
        fig= plt.figure(figsize=(6, 3))
        proj= ccrs.Mollweide(central_longitude=0)


# Plot an empty georeferenced figure using Matplotlib's & Cartopy's functions
    ax= plt.subplot(projection=proj)   # Create a GeoAxes object using the desire projection 
    ax.gridlines(draw_labels=False, linewidth=2, color='gray', alpha=0.1, linestyle='--')
    ax.add_feature(cfeature.BORDERS, linewidth=0.2, edgecolor='red')           # Add a cartographic features (Shapefiles) using Cartopy functions to our subplot
    ax.add_feature(cfeature.COASTLINE, linewidth=0.5, edgecolor='blue')
    ax.stock_img()      # Add a pre-created background using Cartopy functions to our subplot
    
# Plot our data on the empty georeferenced figure  
    data_plot= ds[f"p{resolution}_degree"]   #Define the variable to plot
    data_plot.values[:] = data_plot.values[::-1, :] # Rearange data in descending order
    glacier=data_plot.where(data_plot !=0)  #Mask out all cells where the value equals 0 -no glacier- 
    glaciers=glacier.plot(ax=ax, transform=ccrs.PlateCarree(), cmap='cool', add_colorbar=False) #Plot glaciers 
    labels=plt.colorbar(glaciers, ax=ax, orientation='horizontal', fraction=0.06, pad=0.04) # Generate a colorbar
    labels.set_label(f"{variable}", fontsize=10)  # Set a title label

   
    
# plot_global_map("volume_km3",50,"Mollweide") 
# %% 2.1 Tasks/ Subsection 3 "Call The Function"


plot_variable=input("Please choose the desire data to plot (volume_km3, area_km2 or count)..")
plot_resolution=input("Please choose the desire resoluation(05, 10, 25, 50)..")
plot_projection=input("Please choose the desire projection(SouthPolarStereo, NorthPolarStereo, Mercator, Mollweide)..")

plot_global_map(plot_variable,plot_resolution,plot_projection)


# %% 2.1 Tasks/ Subsection 4

import warnings
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
from cartopy import crs as ccrs, feature as cfeature

def plot_regional_maps(region, variable, resolution):
    
    
# Load the dataset NOTE:Change the path to where your datasets is stored                    <<<<----------------
    dataset = (f"D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/p{resolution}_degree_glacier_{variable}.nc")
    mask_path = ("D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/RGI6_mask.nc")
    ds = xr.open_dataset(dataset)
    mask_ds = xr.open_dataset(mask_path)
    
    
# Bounding box where region exists    
    mask_var = mask_ds[f"region_{region}"]
    valid = mask_var != 0
    lon_min = float(mask_var.longitude.where(valid).min())
    lon_max = float(mask_var.longitude.where(valid).max())
    lat_min = float(mask_var.latitude.where(valid).min())
    lat_max = float(mask_var.latitude.where(valid).max())
    
    
# Define a dictionary of region names and the projection corresponding to the region index 
    region_info = { 
        1:  ("Alaska", "NorthPolarStereo"),                               # 1-Alaska
        2:  ("W Canada & USA", "Mercator"),                               # 2-W Canada & USA
        3:  ("Arctic Canada North", "NorthPolarStereo"),                  # 3-Arctic Canada North
        4:  ("Arctic Canada South", "NorthPolarStereo"),                  # 4-Arctic Canada South
        5:  ("Greenland Periphery", "NorthPolarStereo"),                  # 5-Greenland Periphery
        6:  ("Iceland", "NorthPolarStereo"),                              # 6-Iceland
        7:  ("Svalbard", "NorthPolarStereo"),                             # 7-Svalbard
        8:  ("Scandinavia", "Mercator"),                                  # 8-Scandinavia
        9:  ("Russian Arctic", "NorthPolarStereo"),                       # 9-Russian Arctic
        10: ("North Asia", "Mercator"),                                   # 10-North Asia
        11: ("Central Europe", "Mercator"),                               # 11-Central Europe
        12: ("Caucasus & Middle East", "Mercator"),                       # 12-Caucasus & Middle East
        13: ("Central Asia", "Mercator"),                                 # 13-Central Asia
        14: ("South Asia West", "Mercator"),                              # 14-South Asia West
        15: ("South Asia East", "Mercator"),                              # 15-South Asia East
        16: ("Low Latitudes (widely dispersed)", "Mollweide"),            # 16-Low Latitudes (widely dispersed)
        17: ("Southern Andes", "SouthPolarStereo"),                       # 17-Southern Andes
        18: ("New Zealand (southern hemisphere)", "SouthPolarStereo"),    # 18-New Zealand (southern hemisphere)
        }


# Guid users to choose a predefined region 
    if region not in region_info:
        raise ValueError(f"region index {region} is not in predefined list. please choose index from (1 to 18)")  
    
    region_name, proj_key= region_info[region] # Assign variables in the tuples with variable names

# Define a figure object & a projection object AND store them to use it later on              
    if proj_key == "SouthPolarStereo":
        fig = plt.figure(figsize=(4, 4))
        proj = ccrs.SouthPolarStereo()
    elif proj_key == "NorthPolarStereo":
        fig = plt.figure(figsize=(4, 4))
        proj = ccrs.NorthPolarStereo()
    elif proj_key == "Mercator":
        fig = plt.figure(figsize=(4.8, 4))
        proj = ccrs.Mercator()
    else:
        fig = plt.figure(figsize=(6, 4))
        proj = ccrs.Mollweide(central_longitude=0)

# Plot an empty georeferenced figure using Matplotlib's & Cartopy's functions        
    ax = plt.subplot(projection=proj)                                                      # Create a GeoAxes object using the desire projection
    ax.gridlines(draw_labels=False, linewidth=2, color='gray', alpha=0.1, linestyle='--')
    ax.add_feature(cfeature.BORDERS, linewidth=0.2, edgecolor='red')                       # Add a cartographic features (Shapefiles) using Cartopy functions to our subplot
    ax.add_feature(cfeature.COASTLINE, linewidth=0.5, edgecolor='blue')
    ax.stock_img()                                                                         # Add a pre-created background using Cartopy functions to our subplot
    ax.set_extent([lon_min, lon_max, lat_min, lat_max], crs=ccrs.PlateCarree())            # Set the geographic bounding box using set_extent() function


# Plot our data on the empty georeferenced figure
    data_plot = ds[f"p{resolution}_degree"]           #Define the variable to plot            
    data_plot.values[:] = data_plot.values[::-1, :]   # Rearange data in descending order
    mask = data_plot.where(data_plot != 0)                                   # Mask out all cells where the value equals 0 -no glacier-  
    glaciers = mask.plot(ax=ax, transform=ccrs.PlateCarree(), cmap='cool', add_colorbar=False) # Plot glaciers
    cb = plt.colorbar(glaciers, ax=ax, orientation='horizontal', fraction=0.03, pad=0.04)  # Generate a colorbar
    cb.set_label(f"{region_name} glaciers ({variable})", fontsize=7) # Set a title label
    
    return lon_min, lon_max, lat_min, lat_max,region_info[region]

# plot_regional_maps(5, "area_km2", 50)
# %% 2.1 Tasks/ Subsection 4 "Call The Function"

var=input("Please choose the desire data to plot (volume_km3, area_km2 or count)..")  
res=input("Please choose the desire resoluation(05, 10, 25, 50)..")

region_info={}    
for reg in range(1, 19):
    # print(reg)
    reg_lon_lat=plot_regional_maps(reg, var, res)
    region_info[reg] = reg_lon_lat


# %% 2.1 Tasks/ Subsection 5

import warnings
import xarray as xr
import numpy as np
import pandas as pd

def glacier_stats(region, variable, resolution):
    
# Load the dataset NOTE:Change the path to where your datasets is stored  <<<------------
    data_path = (f"D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/p{resolution}_degree_glacier_{variable}.nc")
    RGI_path = ("D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/RGI6_mask.nc")
    ds = xr.open_dataset(data_path)
    RGI_ds = xr.open_dataset(RGI_path)
    
# Create a dictionary of region names and the projection corresponding to the region index 
    region_info = { 
        1:  ("Alaska", "NorthPolarStereo"),                               # 1-Alaska
        2:  ("W Canada & USA", "Mercator"),                               # 2-W Canada & USA
        3:  ("Arctic Canada North", "NorthPolarStereo"),                  # 3-Arctic Canada North
        4:  ("Arctic Canada South", "NorthPolarStereo"),                  # 4-Arctic Canada South
        5:  ("Greenland Periphery", "NorthPolarStereo"),                  # 5-Greenland Periphery
        6:  ("Iceland", "NorthPolarStereo"),                              # 6-Iceland
        7:  ("Svalbard", "NorthPolarStereo"),                             # 7-Svalbard
        8:  ("Scandinavia", "Mercator"),                                  # 8-Scandinavia
        9:  ("Russian Arctic", "NorthPolarStereo"),                       # 9-Russian Arctic
        10: ("North Asia", "Mercator"),                                   # 10-North Asia
        11: ("Central Europe", "Mercator"),                               # 11-Central Europe
        12: ("Caucasus & Middle East", "Mercator"),                       # 12-Caucasus & Middle East
        13: ("Central Asia", "Mercator"),                                 # 13-Central Asia
        14: ("South Asia West", "Mercator"),                              # 14-South Asia West
        15: ("South Asia East", "Mercator"),                              # 15-South Asia East
        16: ("Low Latitudes (widely dispersed)", "Mollweide"),            # 16-Low Latitudes (widely dispersed)
        17: ("Southern Andes", "SouthPolarStereo"),                       # 17-Southern Andes
        18: ("New Zealand (southern hemisphere)", "SouthPolarStereo"),    # 18-New Zealand (southern hemisphere)   
        }
    
# Which regions to compute  (providing an option to copmute all region at once)  
    if str(region).lower() == "all":
        regions = list(region_info.keys())
    else:
        regions = [region]
# Guide users to choose a predefined region         
    for reg in regions:
        if reg not in region_info:
            raise ValueError(f"region index {region} is not in predefined list. please choose index from (1 to 18) OR you have an option to copmute all region at once -region= all-")
   
# Compute statistic from our datasets      

# A- Identify glacier pixel cells for the region/regions
    rows= []
    ds_var= ds[f"p{resolution}_degree"]          # Globle glacier information (e.g. Globle glacier's area )
    ds_var.values[:] = ds_var.values[::-1, :]    # Rearange data
    
    for r in regions:
        RGI_ds_var = RGI_ds[f"region_{r}"] # The geographic bounding box informations per region
        glacier=ds_var.where(ds_var!=0)  # remove no-glacier cells
        glacier_region=glacier.where(RGI_ds_var) # remove glacier cells out of the region (e.g. Alaska glacier's area )
        glacier_val= glacier_region.values # store glacier cell values of the region
        
        
# B- Use numpy module to compute statistic  
        stats = dict(total=float(np.nansum(glacier_val)),   # Create a dictionary contain statistics 
                     mean=float(np.nanmean(glacier_val)),
                     median=float(np.nanmedian(glacier_val)),
                     std=float(np.nanstd(glacier_val)),
                     count=int(np.count_nonzero(np.isfinite(glacier_val))))       # Number of glaciers 
       
        rows.append({"RGI_index": r, "region_name": region_info[r][0], **stats}) # Merge statistics(dictionary) with the "created" one AND append it to the empty list   

# C- Use pandas module to convert list to DataFrame        
    data_frame = pd.DataFrame(rows).set_index("RGI_index")    
    return data_frame   
    
g_stats=glacier_stats("all", "area_km2", 50)                    
# %% 2.1 Tasks/ Subsection 5 "Call The Function"
reg=input("please choose region index from (1 to 18) OR you have an option to copmute all region at once (reg= all)...") 
var=input("Please choose the desire data to plot (volume_km3, area_km2 or count)..")  
res=input("Please choose the desire resoluation(05, 10, 25, 50)..")

g_stats=glacier_stats(reg, var, res)

# %% 2.1 Tasks/ Subsection 6


import warnings
import xarray as xr
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from cartopy import crs as ccrs, feature as cfeature




def plot_global_map_with_stats(variable, resolution, projection, stat_var):

    
# Load the dataset NOTE:Change the path to where your datasets is stored                    <<<<----------------
    dataset=f"D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/p{resolution}_degree_glacier_{variable}.nc"
    RGI6="D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/RGI6_mask.nc"
    ds=xr.open_dataset(dataset)
    RGI_ds=xr.open_dataset(RGI6)

# Create a dictionary of region names corresponding to the region index 
    region_info = { 
        1:  ("Alaska"),                               # 1-Alaska
        2:  ("W Canada & USA"),                       # 2-W Canada & USA
        3:  ("Arctic Canada North"),                  # 3-Arctic Canada North
        4:  ("Arctic Canada South"),                  # 4-Arctic Canada South
        5:  ("Greenland Periphery"),                  # 5-Greenland Periphery
        6:  ("Iceland"),                              # 6-Iceland
        7:  ("Svalbard"),                             # 7-Svalbard
        8:  ("Scandinavia"),                          # 8-Scandinavia
        9:  ("Russian Arctic"),                       # 9-Russian Arctic
        10: ("North Asia"),                           # 10-North Asia
        11: ("Central Europe"),                       # 11-Central Europe
        12: ("Caucasus & Middle East"),               # 12-Caucasus & Middle East
        13: ("Central Asia"),                         # 13-Central Asia
        14: ("South Asia West"),                      # 14-South Asia West
        15: ("South Asia East"),                      # 15-South Asia East
        16: ("Low Latitudes (widely dispersed)"),     # 16-Low Latitudes (widely dispersed)
        17: ("Southern Andes"),                       # 17-Southern Andes
        18: ("New Zealand (southern hemisphere)"),    # 18-New Zealand (southern hemisphere)   
        }

# Create a dictionary of the statistical variables corresponding to the numpy's function to compute statistic (Dictionary & Numpy module)      
    stat_variables = { 
        "total"  :  ("float(np.nansum(glacier_val))"),                         # Total
        "mean"   :  ("float(np.nanmean(glacier_val))"),                        # Mean
        "median" :  ("float(np.nanmedian(glacier_val))"),                      # Median
        "std"    :  ("float(np.nanstd(glacier_val))"),                         # Std
        "count"  :  ("int(np.count_nonzero(np.isfinite(glacier_val)))"),       # Count
        } 
    

     
# Compute statistic from our datasets     
  
    regions = list(region_info.keys())  
    
# A- Idintify glacier pixel cells for the region/regions
    rows= []
    ds_var= ds[f"p{resolution}_degree"]          # Define the data variable to Compute statistic and to plot [Globle glacier information (e.g. Globle glacier's area )]
    ds_var.values[:] = ds_var.values[::-1, :]    # Rearange data
    
    for r in regions:
        RGI_ds_var = RGI_ds[f"region_{r}"] # The geographic bounding box informations per region
        glacier=ds_var.where(ds_var!=0)  # remove no-glacier cells
        glacier_region=glacier.where(RGI_ds_var) # remove glacier cells out of the region (e.g. Alaska glacier's area )
        glacier_val= glacier_region.values # store glacier cell values of the region    
        
# B- Extract a dictionary contain the statistic we want to compute        
        stat= eval(stat_variables[stat_var])
        stat_dic= {stat_var: stat}
        
        
        rows.append({"RGI_index": r, "region_name": region_info[r], **stat_dic}) # Merge the statistic(dictionary) with the "created" one AND append it to the empty list
        
# C- Use pandas module to convert list to DataFrame      
  
    data_frame = pd.DataFrame(rows).set_index("RGI_index")           

      
# If Condition to choose the desire projection (1- SouthPolarStereo 2-NorthPolarStereo 3-Mercator 4-Mollweide  respectively..)
# Cartopy provides multiple projections and features
    if projection=="SouthPolarStereo":
        fig= plt.figure(figsize=(3, 3))          # Define a figure object
        proj= ccrs.SouthPolarStereo()            # Define a projection object and store the definition of the map projection to use it later on
    elif projection=="NorthPolarStereo":
        fig= plt.figure(figsize=(3, 3))
        proj= ccrs.NorthPolarStereo()
    elif projection=="Mercator":
        fig= plt.figure(figsize=(3.50907018473, 3))
        proj= ccrs.Mercator()
    else:  
        fig= plt.figure(figsize=(6, 3))
        proj= ccrs.Mollweide(central_longitude=0)


# Plot an empty georeferenced figure using Matplotlib's & Cartopy's functions
    ax= plt.subplot(projection=proj)   # Create a GeoAxes object using the desire projection 
    ax.gridlines(draw_labels=False, linewidth=2, color='gray', alpha=0.1, linestyle='--')
    ax.add_feature(cfeature.BORDERS, linewidth=0.2, edgecolor='red')           # Add a cartographic features (Shapefiles) using Cartopy functions to our subplot
    ax.add_feature(cfeature.COASTLINE, linewidth=0.5, edgecolor='blue')
    ax.stock_img()      # Add a pre-created background using Cartopy functions to our subplot
    
# Plot our data on the empty georeferenced figure  

    glaciers=glacier.plot(ax=ax, transform=ccrs.PlateCarree(), cmap='cool', add_colorbar=False) #Plot glaciers 
    labels=plt.colorbar(glaciers, ax=ax, orientation='horizontal', fraction=0.06, pad=0.04) # Generate a colorbar
    labels.set_label(f"{variable}", fontsize=10)  # Set a title label
    


# Write the chosen statistic on the map for each region

    ax.set_title(f"{stat_var.capitalize()} of {variable} per RGI region", fontsize=10) # Set up the title label

    for r in data_frame.index:

# A- Find the centroid of the region to place the statactic value        
        mask = RGI_ds[f"region_{r}"] 
        y, x = np.where(mask)       # "np.where(mask)"--> Grid_Positions--> Rows and Columns of the True cells (2D mask array).  
                                    # y= vertical direction → corresponds to latitude     (1D mask array).
                                    # x= horizontal direction → corresponds to longitude  (1D mask array).  
        # print(RGI_ds.coords) to Check coordinates name in the dataset (RGI)                            
        lat_c = float(np.mean(RGI_ds["latitude"].values[y]))   # Compute the centroid in degrees
        lon_c = float(np.mean(RGI_ds["longitude"].values[x])) 
        
# B- find the statactic value from the data_frame to plot        
        val = data_frame.loc[r, stat_var]
        label = f"{val:.1f}"    # Round the value
        ax.text(lon_c, lat_c, label,
                transform=ccrs.PlateCarree(),
                ha='center', va='center', fontsize=6, color='black',
                bbox=dict(facecolor='white', alpha=0.6, edgecolor='none'))                
                                        
    return data_frame

chosen_stat_per_region=plot_global_map_with_stats("volume_km3",50,"Mercator", "count") 
# %% 2.1 Tasks/ Subsection 6 "Call The Function"


plot_variable=input("Please choose the desire data to plot (volume_km3, area_km2 or count)..")
plot_resolution=input("Please choose the desire resoluation(05, 10, 25, 50)..")
plot_projection=input("Please choose the desire projection(SouthPolarStereo, NorthPolarStereo, Mercator, Mollweide)..")
plot_chosen_statistic=input("Please choose the desire statistic to compute and to plot (total, mean, median, std, count )..")

chosen_stat_per_region=plot_global_map_with_stats(plot_variable,plot_resolution,plot_projection, plot_chosen_statistic) 

# %% 2.1 Tasks/ Subsection 7
import xarray as xr
import numpy as np
import pandas as pd
import os


def glacier_order_region_3(folder_path):
    # Open a single NetCDF file
    
    Dic_of_total_volume_cubic_m_per_glacier={}    # Creat an empty dictionary to append glacier volumes later on
    for filename in os.listdir(folder_path):      # Loop through the dataset of  composite thickness RGI60-03  (3-Arctic Canada North)
        full_path = os.path.join(folder_path, filename)
        ds = xr.open_dataset(full_path,engine="netcdf4")


        # Pick ice thickness from data variable "data_vars" (Single data variable)

        print(ds.data_vars)
        ice_thk= ds["RGI60-03.0"] 
        ice_thk_mask = ice_thk.where(ice_thk > 0) # Ice mask for glacier


        # Pick coordinates from "ds.coords" (x/y in meters; the dataset uses latitude/longitude names)

        print(ds.coords)     # --> X= longitude, Y= latitude
        y = ds["latitude"] 
        x = ds["longitude"] 


        # Compute grid resolution (meters) using numpy modules 

        dx = np.nanmedian(np.abs(np.diff(x.values, axis=-1))) # .nanmedian() If your coordinate array has small irregular gaps due to projection & ignore nan values 
        dy = np.nanmedian(np.abs(np.diff(y.values, axis=0)))  # .abs() Differences can be negative
        cell_area = dx * dy


        # Statistics (compute the glacier volume m^3)

        total_thickness = ice_thk_mask.sum(skipna=True).values  # [m]
        volume_m3       = total_thickness * cell_area         # [m³]
        glacier_volume_m3= round(float(volume_m3), 1)
        glacier_volume_km3= glacier_volume_m3/1e9
        
        # Appand the glacier volumes (km^3) to the empty dictionary
        Dic_of_total_volume_cubic_m_per_glacier[filename]=glacier_volume_km3
        # Convert the dictionary to dataframe and sort glaciers by order of volume (km^3)
        dataframe = pd.DataFrame.from_dict(Dic_of_total_volume_cubic_m_per_glacier, orient="index", columns=["volume_km3"])
        dataframe = dataframe.sort_values(by="volume_km3", ascending=False)
        
    return dataframe
# %%# %% 2.1 Tasks/ Subsection 7 "Call The Function"
    
#  Please add the path where the glacier’s RGI ID is stored..
Folder_path= r"D:\1 MA 1 SEM\Introduction to Environmental Programming\Project00\netcdf_global_fraction-of-degree_grids\Converted_composite_thickness_RGI60-03\Converted_composite_thickness_RGI60-03"

glacier_volumes_km3=glacier_order_region_3(Folder_path)
    

# %% 2.1 Tasks/ Subsection 8
import warnings
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
from cartopy import crs as ccrs, feature as cfeature


def plot_global_map(variable, projection, future_senario, future_year):

#-------------------------------------------------------------------<<< global-fraction-of-degree-grids # Task(3) >>>
    
# Load the dataset NOTE:Change the path to where your datasets is stored                    <<<<----------------
    dataset=f"D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/p50_degree_glacier_{variable}.nc"
    # RGI6="D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/netcdf_global_fraction-of-degree_grids/RGI6_mask.nc"
    ds=xr.open_dataset(dataset)
    # RGI_ds=xr.open_dataset(RGI6)


# If Condition to choose the desire projection (1- SouthPolarStereo 2-NorthPolarStereo 3-Mercator 4-Mollweide  respectively..)
# Cartopy provides multiple projections and features
    if projection=="SouthPolarStereo":
        fig= plt.figure(figsize=(3, 3))          # Define a figure object
        proj= ccrs.SouthPolarStereo()            # Define a projection object and store the definition of the map projection to use it later on
    elif projection=="NorthPolarStereo":
        fig= plt.figure(figsize=(3, 3))
        proj= ccrs.NorthPolarStereo()
    elif projection=="Mercator":
        fig= plt.figure(figsize=(3.50907018473, 3))
        proj= ccrs.Mercator()
    else:  
        fig= plt.figure(figsize=(6, 3))
        proj= ccrs.Mollweide(central_longitude=0)


# Plot an empty georeferenced figure using Matplotlib's & Cartopy's functions
    ax= plt.subplot(projection=proj)   # Create a GeoAxes object using the desire projection 
    ax.gridlines(draw_labels=False, linewidth=2, color='gray', alpha=0.1, linestyle='--')
    ax.add_feature(cfeature.BORDERS, linewidth=0.2, edgecolor='red')           # Add a cartographic features (Shapefiles) using Cartopy functions to our subplot
    ax.add_feature(cfeature.COASTLINE, linewidth=0.5, edgecolor='blue')
    ax.stock_img()      # Add a pre-created background using Cartopy functions to our subplot
    
# Plot our data on the empty georeferenced figure  
    data_plot= ds[f"p50_degree"]   #Define the variable to plot
    data_plot.values[:] = data_plot.values[::-1, :]
    glacier=data_plot.where(data_plot !=0)  #Mask out all cells where the value equals 0 -no glacier- 
    
    
#-------------------------------------------------------------------<<< Temperature differences between 2020 and a year chosen by the user (CMIP data) >>>
    

# CMIP temperature differences (JJA) between 2020 and a future year
    CMIP=xr.open_dataset(future_senario) # Open the dataset
    years= CMIP["tas"] # Data variable where the information of years exist 
    
# Baseline: 2020 
    baseline_y = years.sel(time=slice("2020", "2020"))  # Select the year of 2020 which only has JJA
    aveg_JJA_tem_2020= baseline_y .mean("time") # Comput the average over time (JJA) for the 2020 year
# Chosen future year    
    future_y = years.sel(time=slice(f"{future_year}", f"{future_year}")) # Select the future year of 2020 which only has JJA
    aveg_JJA_tem_future_year= future_y.mean("time") # Comput the average over time (JJA) for the future year
    

# Compute temperature differences of the two years to plot
    diff_map = aveg_JJA_tem_future_year-aveg_JJA_tem_2020
    # print(diff_map) # Discover differences that we are going to plot



#-------------------------------------------------------------------<<<Regrid both dataset on the same grid USING xr.dataarray.assign_coords function>>>


# Discover the dataset once again
    # print(CMIP.data_vars)  
    # print(CMIP.dims)
    # print(CMIP.coords)
    # print(CMIP["lon"])
    
# change the coords name of CMIP data to match "global-fraction-of-degree-grids" dataset (latitude & longitude)

    diff_map = diff_map.rename({"lat": "latitude"})    
    diff_map = diff_map.rename({"lon": "longitude"}) 

# Convert longitudes of computed ΔT "diff_map" to [-180, 180]  (CMIP uses [0, 360])
  
    lon_wrapped = ((diff_map["longitude"] + 180) % 360) - 180
    diff_map = diff_map.assign_coords({"longitude": lon_wrapped}).sortby("longitude") 

# Regrid computed ΔT "diff_map"  to the glacier grid
   
    diff_map_on_glacier = diff_map.interp_like(glacier, method="linear")       # Performs bilinear interpolation
    diff_map_on_glacier = diff_map_on_glacier.assign_coords(latitude=glacier["latitude"], longitude=glacier["longitude"]) # "xr.dataarray.assign_coords" function to assign the coords
    
    
#-------------------------------------------------------------------<<< Plot Glaciers and Temperatures ΔT on GeoAxes >>>        
        

# A- Plot glaciers   

    glaciers = glacier.plot(ax=ax,transform=ccrs.PlateCarree(),cmap='cool',add_colorbar=False,zorder=1) 
    labels = plt.colorbar(glaciers, ax=ax, orientation='horizontal', fraction=0.05, pad=0.04)  # Generate a colorbar
    labels.set_label(f"{variable}", fontsize=7)  # Set a title label

# A- Plot ΔT "diff_map"  

    overlay = diff_map_on_glacier.plot(ax=ax,transform=ccrs.PlateCarree(),cmap="RdBu_r",robust=True,add_colorbar=False,zorder=2,alpha=0.6)
    cb = plt.colorbar(overlay, ax=ax, orientation="vertical", fraction=0.04, pad=0.02) # Generate a colorbar
    cb.set_label("Near-Surface Air Temperature [K]", fontsize=7) # Set a title label

    plt.title(f" Near-Surface ΔT of 2020 {future_year} over Glacier Map", fontsize=7) # Set a title


# %% 2.1 Tasks/ Subsection 8 "Call The Function"

#  Add the path of the future senario <<<<----------------

plot_future_senario_01="D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/SSP/SSP-5.85/tas_Amon_MPI-ESM1-2-LR_ssp585_r1i1p1f1_gn_20200616-21000816.nc"
# plot_future_senario_02="D:/1 MA 1 SEM/Introduction to Environmental Programming/Project00/SSP/SSP-1.26/tas_Amon_MPI-ESM1-2-LR_ssp126_r1i1p1f1_gn_20200616-21000816.nc"

plot_variable=input("Please choose the desire data to plot (volume_km3, area_km2 or count)..")
plot_projection=input("Please choose the desire projection(SouthPolarStereo, NorthPolarStereo, Mercator, Mollweide)..")
Plot_future_year=input("Please choose a future year to compute Near-Surface ΔT, choose between (2021 to 2100) ..")


plot_global_map(plot_variable, plot_projection, plot_future_senario_01, Plot_future_year)    









