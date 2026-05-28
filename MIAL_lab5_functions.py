#####################
# Block 1:  Import the packages you'll need
# 
# 

import os, sys
import rasterio
import geopandas as gpd
print("sanity_check")



####################
# Block 2: 
# set the working directory to the directory where the data are

# Change this to the directory where your data are

data_dir = r"X:\2026\Spring\GEOG562\Students\aldretem\Lab5_2026\data"
os.chdir(data_dir)
print(os.getcwd())


##################
# Block 3: 
#   Set up a new smart raster class using rasterio  
#    that will have a method called "calculate_ndvi"


class SmartRaster:

    def __init__(self, raster_path):

        self.raster_path = raster_path

        if not os.path.exists(self.raster_path):
            raise FileNotFoundError(f"{self.raster_path} does not exist.")

        self.metadata = self._extract_metadata()


    def _extract_metadata(self):

        with rasterio.open(self.raster_path) as src:

            bounds = [[src.bounds.left, src.bounds.top],
                      [src.bounds.right, src.bounds.bottom]]

            x_dim = src.width
            y_dim = src.height
            n_bands = src.count
            crs = src.crs
            pixel_type = src.dtypes[0]

            return {
                "bounds": bounds,
                "x_dim": x_dim,
                "y_dim": y_dim,
                "n_bands": n_bands,
                "crs": crs,
                "pixel_type": pixel_type
            }


    def calculate_ndvi(self, output_file, nir_band=4, red_band=3):

        """Calculate NDVI using the NIR and Red bands."""

        okay = True

        try:

            with rasterio.open(self.raster_path) as src:

                nir = src.read(nir_band).astype("float32")
                red = src.read(red_band).astype("float32")

                ndvi = (nir - red) / (nir + red)

                profile = src.profile.copy()

                profile.update(
                    dtype="float32",
                    count=1,
                    nodata=-9999
                )

                ndvi[~((ndvi >= -1) & (ndvi <= 1))] = -9999

                with rasterio.open(output_file, "w", **profile) as dst:
                    dst.write(ndvi.astype("float32"), 1)

            return okay, output_file

        except Exception as e:

            okay = False
            return okay, e


##################
# Block 4:
#   Set up a new smart vector class using geopandas
#   that will have a method similar to what did in lab 4
#   to calculate the zonal statistics for a raster
#   and add them as a column to the attribute table of the vector


class SmartVectorLayer:

    def __init__(self, vector_path):

        self.vector_path = vector_path

        if not os.path.exists(self.vector_path):
            raise FileNotFoundError(f"{self.vector_path} does not exist.")

        self.gdf = gpd.read_file(self.vector_path)


    def zonal_stats_to_field(self, raster_path, output_field="NDVI_mean"):

        okay = True

        try:

            import numpy as np
            from rasterio.mask import mask

            mean_values = []

            with rasterio.open(raster_path) as src:

                if self.gdf.crs != src.crs:
                    self.gdf = self.gdf.to_crs(src.crs)

                for geom in self.gdf.geometry:

                    try:

                        out_image, out_transform = mask(
                            src,
                            [geom],
                            crop=True
                        )

                        data = out_image[0]

                        if src.nodata is not None:
                            data = data[data != src.nodata]

                        data = data[np.isfinite(data)]

                        if len(data) > 0:
                            mean_values.append(float(np.mean(data)))
                        else:
                            mean_values.append(None)

                    except Exception:

                        mean_values.append(None)

            self.gdf[output_field] = mean_values

            print(f"Zonal stats added to field '{output_field}'.")

            return okay

        except Exception as e:

            print(f"Problem calculating zonal statistics: {e}")

            okay = False

            return okay


    def save_as(self, output_path):

        self.gdf.to_file(output_path)

        print(f"Saved to {output_path}")


