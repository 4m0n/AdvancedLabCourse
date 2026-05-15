import pandas as pd
from astropy.io import fits
import os
import numpy as np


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