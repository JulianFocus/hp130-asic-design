******************************
    *** Current DC sweep using a MOS device  ***
    ********************************************
    ** IHP 130 nm library **
    .lib /home/gonza/cad/IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/cornerMOSlv.lib mos_tt_mismatch
    *.lib /home/gonza/cad/IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/cornerMOShv.lib mos_tt
    .lib /home/gonza/cad/IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/cornerHBT.lib hbt_typ_mismatch
    .lib /home/gonza/cad/IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/cornerRES.lib res_typ_mismatch
    .lib /home/gonza/cad/IHP-Open-PDK/ihp-sg13g2/libs.tech/ngspice/models/cornerCAP.lib cap_typ_mismatch

    XM1 VF1 VF1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=1
    XM2 net1 net1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=10
    XR1 GND VF1 sub! rppd w=0.5e-6 l=0.18u m=1 b=0
    XR2 GND VF2 sub! rppd w=0.5e-6 l=0.18u m=1 b=0
    XR4 GND VREF sub! rppd w=0.5e-6 l=0.18u m=1 b=0
    XM3 VF1 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
    XM4 VF2 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
    XM5 VREF net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
    XR3 net1 VF2 sub! rppd w=0.5e-6 l=0.18u m=1 b=0
    
    V1 VPOS GND 1.2
    V2 sub! GND 0
    
    R6 net2 net3 1k m=1
    C1 net2 GND 150p m=1
    alimit1 %vd( VF1 VF2 ) %vd( net3 GND ) alimit1
    .model alimit1 limit ( gain=1000 out_lower_limit=0 out_upper_limit=1.2 )

    ** Simulator options
    .option filetype=ascii
    .end
    