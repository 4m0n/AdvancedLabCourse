import pandas as pd
from astropy.io import fits
import os
import numpy as np
import matplotlib.pyplot as plt

class FITS:
    def __init__(self, data=None, header=None, name = "",type = "", time="", exposure=0, frames=0, ID=0, temp=0, comment="", task=0):
        self.data = data
        self.header = header
        self.name = name
        self.type = type
        self.time = time
        self.exposure = exposure
        self.frames = frames
        self.ID = ID
        self.temp = temp
        self.comment = comment
        self.task = task
        
    def print(self):
        string = f"Name: {self.name}\nType: {self.type}\nTime: {self.time}\nExposure: {self.exposure}\nFrames: {self.frames}\nID: {self.ID}\nTemp: {self.temp}\nComment: {self.comment}\nTask: {self.task}"
        print(string)
        
def get_info(name):
    info_df = pd.read_excel("data/CCD_protocoll.xlsx", index_col=0)  
    info_df = info_df[~info_df["First ID"].isna()]
    info_df = info_df[info_df["First ID"].astype(str) != "nan"]
    info = info_df[info_df["First ID"].astype(int) == int(name)]    
    spalten = ['Time','Type', 'Exposure [s]', 'Frames', 'First ID', 'Temp [°C]', 'Comment', 'Tasknr.']
    info = info.reset_index()
    info = info[spalten]
    return info

def get_name(name):
    dateien = os.listdir('data')    
    name = f"-0{name}-"
    for datei in dateien:
        if name in datei:
            return datei
    else:
        print(f"Not found: {name}")

def load(pic_ids):
    if type([1,2]) != type(pic_ids):
        pic_ids = [pic_ids]
    data = []
    info_df = pd.read_excel("data/CCD_protocoll.xlsx", index_col=0)  
    info_df_ids = info_df["First ID"].values
    first_pic = 0
    for pic_id in pic_ids:
        name = get_name(pic_id)
        hdul = fits.open(f"data/{name}")
        daten = np.array(hdul[0].data).astype(float)
        header = hdul[0].header
        hdul.close()
        # parameter 
        if pic_id in info_df_ids:
            first_pic = pic_id
        info = get_info(first_pic)
        obj = FITS(data=daten, header=header, name=name,type=info["Type"].values[0], time=info["Time"].values[0], exposure=info["Exposure [s]"].values[0], frames=info["Frames"].values[0], ID=info["First ID"].values[0], temp=info["Temp [°C]"].values[0], comment=info["Comment"].values[0], task=info["Tasknr."].values[0])
        data.append(obj)
    if len(data) == 1:
        data = data[0]
    return data

def get_bias():
    biase = load(list(range(761,781)))
    data = [val.data for val in biase]
    bias = np.mean(data, axis=0)
    return bias

def get_scaled_dark(time):
    dark_time = 300
    scale_time = dark_time / time
    darks = load([603,604,605,606,607])
    master_bias = get_bias()
    data = [val.data-master_bias for val in darks]
    master_dark = np.mean(data, axis=0)/scale_time
    return master_dark
    
    
def nice_plot(x,y,title,x_label,y_label, size=(8,5)):
    # A4 ist ca. (11.7, 8.3) inch (Querformat)
    a4_width = 11.7
    scale = size[0] / a4_width  # Skaliere nach Breite

    base_fontsize = 28  # z.B. 14pt für A4
    fontsize = base_fontsize * scale

    plt.figure(figsize=size)
    plt.scatter(x, y, color='royalblue', edgecolor='k', s=40)
    plt.xlabel(x_label, fontsize=fontsize)
    plt.ylabel(y_label, fontsize=fontsize)
    plt.title(title, fontsize=fontsize * 1.1)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.xticks(fontsize=fontsize * 0.9)
    plt.yticks(fontsize=fontsize * 0.9)
    plt.tight_layout()
    plt.savefig(f"plots/{title}.pdf")
    plt.show()
    
def nice_imshow(img, title, size=(8, 5), cmap='inferno', colorbar=True,vmin=None, vmax=None, save = True):
    # A4 ist ca. (11.7, 8.3) inch (Querformat)
    a4_width = 11.7
    scale = size[0] / a4_width

    base_fontsize = 16
    fontsize = base_fontsize * scale

    plt.figure(figsize=size)
    im = plt.imshow(img, cmap=cmap, aspect='auto')
    plt.title(title, fontsize=fontsize * 1.1)
    plt.xticks(fontsize=fontsize * 0.9)
    plt.yticks(fontsize=fontsize * 0.9)
    plt.grid(False)
    if colorbar:
        cbar = plt.colorbar(im)
        cbar.ax.tick_params(labelsize=fontsize * 0.9)
    if vmin != None:
        im.set_clim(vmin, vmax)
    plt.tight_layout()
    if save:
        plt.savefig(f"plots/{title}.pdf")
    plt.show()