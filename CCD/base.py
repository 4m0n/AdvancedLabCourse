import pandas as pd
from astropy.io import fits
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import rotate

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

def get_scaled_dark(time, single = False):
    dark_time = 300
    scale_time = dark_time / time
    darks = load([603,604,605,606,607])
    if single:
        darks = [load(603)]
    master_bias = get_bias()
    data = [val.data-master_bias for val in darks]
    master_dark = np.mean(data, axis=0)/scale_time
    return master_dark

def get_flat():
    biase = load(list(range(841,841+10)))
    data = [val.data for val in biase]
    flat = np.mean(data, axis=0)
    flat = flat / np.mean(flat)
    return flat
    
    
def nice_plot(x,y,title,x_label,y_label, size=(8,5), type = "scatter"):
    # A4 ist ca. (11.7, 8.3) inch (Querformat)
    a4_width = 11.7
    scale = size[0] / a4_width  # Skaliere nach Breite

    base_fontsize = 20  # z.B. 14pt für A4
    fontsize = base_fontsize * scale

    plt.figure(figsize=size)
    if type == "scatter":
        plt.scatter(x, y, color='royalblue', edgecolor='k', s=40)
    else:
        plt.plot(x, y, color='royalblue', linestyle='-', linewidth=2)
    plt.xlabel(x_label, fontsize=fontsize)
    plt.ylabel(y_label, fontsize=fontsize)
    plt.title(title, fontsize=fontsize * 1.1)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.xticks(fontsize=fontsize * 0.9)
    plt.yticks(fontsize=fontsize * 0.9)
    plt.tight_layout()
    plt.savefig(f"plots/{title}.pdf")
    plt.show()
    
def nice_imshow(img, title, size=(8, 5), cmap='inferno', colorbar=True,vmin=None, vmax=None, save = True, rotate_angle = 0):
    # A4 ist ca. (11.7, 8.3) inch (Querformat)
    a4_width = 11.7
    scale = size[0] / a4_width

    base_fontsize = 16
    fontsize = base_fontsize * scale
    if rotate_angle != 0:
        img = rotate(img, rotate_angle, reshape=True)

    plt.figure(figsize=size)
    im = plt.imshow(img, cmap=cmap, aspect='equal', vmin = vmin, vmax = vmax)
    plt.title(title, fontsize=fontsize * 1.1)
    # plt.xticks(fontsize=fontsize * 0.9)
    # plt.yticks(fontsize=fontsize * 0.9)
    plt.xticks([])
    plt.yticks([])
    plt.grid(False)
    if colorbar:
        cbar = plt.colorbar(im)
        cbar.ax.tick_params(labelsize=fontsize * 0.9)
    plt.tight_layout()
    if save:
        plt.savefig(f"plots/{title}.pdf", bbox_inches='tight', pad_inches=0)
    plt.show()
    

def nice_imshow2(
    img1,
    img2,
    title1="Image 1",
    title2="Image 2",
    size=(12, 5),
    cmap="inferno",
    colorbar=True,
    vmin=None,
    vmax=None,
    save=True,
    filename="comparison.pdf",
    rotate_angle=0
):
    if rotate_angle != 0:
        img1 = rotate(img1, rotate_angle, reshape=True)
        img2 = rotate(img2, rotate_angle, reshape=True)
    # Falls keine Grenzen angegeben sind:
    if vmin is None:
        vmin = min(np.nanmin(img1), np.nanmin(img2))
    if vmax is None:
        vmax = max(np.nanmax(img1), np.nanmax(img2))
    fig, axes = plt.subplots(
        1, 2,
        figsize=size,
        constrained_layout=False
    )
    fig.subplots_adjust(wspace=0.1)
    im1 = axes[0].imshow(
        img1,
        cmap=cmap,
        aspect='equal',
        vmin=vmin,
        vmax=vmax
    )
    im2 = axes[1].imshow(
        img2,
        cmap=cmap,
        aspect='equal',
        vmin=vmin,
        vmax=vmax
    )
    axes[0].set_title(title1)
    axes[1].set_title(title2)
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
    if colorbar:
        cbar = fig.colorbar(
            im2,
            ax=axes,
            #location='right',
            shrink=0.9,
            orientation = "horizontal"
        )
        cbar.ax.tick_params(labelsize=12)
    if save:
        plt.savefig(
            f"plots/{filename}",
            bbox_inches='tight',
            pad_inches=0
        )
    plt.show()