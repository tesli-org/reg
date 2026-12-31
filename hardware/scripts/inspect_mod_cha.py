import sys; sys.path.insert(0,'/workspace/bohm/kicad/reg-v2/scripts')
from kicad_gen import load_flattened_symbol as L
for lib,s in [('Analog_ADC','ADS1115IDGS'),('Connector_Generic','Conn_02x06_Odd_Even'),('Transistor_FET','BSS138'),('Mechanical','Shield'),('reg-v1','TMP118MBIYMSR'),('Comparator','TLV3501AIDBV'),('Regulator_Linear','TPS7A4101DGN'),('Regulator_Linear','LT3042xMSE'),('Regulator_Linear','LP5907MFX-2.8'),('Device','D_Zener'),('Device','R_Potentiometer')]:
    try:
        e,p=L(lib,s,{'reg-v1':'/workspace/bohm/kicad/reg-v2/mod-cha/reg-v1.kicad_sym'})
        print(lib,s,p)
    except Exception as ex: print(lib,s,'ERR',ex)
