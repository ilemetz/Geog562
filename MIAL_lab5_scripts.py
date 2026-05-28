# Lab 5 scripts

import MIAL_lab5_functions as l5
import importlib

importlib.reload(l5)


# Part 1:

# Assign a variable to the Landsat file

landsat_file = "Landsat_image_corv.tif"


# Pass this to your new smart raster class

r = l5.SmartRaster(landsat_file)

print(r.metadata["bounds"])


# Calculate NDVI and save to an output file

out_ndvi_file = "NDVI_corv_rasterio.tif"

okay, ndvi = r.calculate_ndvi(
    output_file=out_ndvi_file,
    nir_band=4,
    red_band=3
)

if okay:

    print("NDVI calculation successful.")

else:

    print("NDVI calculation failed.")

    print(ndvi)



# Part 2:

# Assign a variable to the parcels data shapefile path

parcels_file = "Benton_County_TaxLots.shp"


# Pass this to your new smart vector class

smart_vector = l5.SmartVectorLayer(parcels_file)


# Calculate zonal statistics and add to the attribute table
# of the parcels shapefile

okay = smart_vector.zonal_stats_to_field(
    raster_path=out_ndvi_file,
    output_field="NDVI_mean"
)

if okay:

    print("Zonal statistics worked.")

else:

    print("Zonal statistics failed.")


# Save the updated shapefile

out_parcels_file = "Benton_County_TaxLots_plusNDVI.shp"

smart_vector.save_as(out_parcels_file)


# Part 3: Optional
# Use matplotlib to make a map of your census tracts
# with the average NDVI values

import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 10))

smart_vector.gdf.plot(
    column="NDVI_mean",
    ax=ax,
    legend=True
)

plt.title("Mean NDVI by Benton County Tax Lot")
plt.axis("off")

plt.savefig("Benton_County_TaxLots_NDVI_mean.png", dpi=300)

plt.show()





