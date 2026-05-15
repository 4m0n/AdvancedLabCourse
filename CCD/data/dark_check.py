from astropy.io import fits

with fits.open('demofile.fits') as hdulist:
    hdu = hdulist[0]
    print(hdu.header)
