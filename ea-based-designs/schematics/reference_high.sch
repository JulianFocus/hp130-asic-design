v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -330 0 -330 40 {lab=VF1}
N -330 0 -290 0 {lab=VF1}
N -290 0 -290 10 {lab=VF1}
N -95 0 -95 40 {lab=Vd}
N -95 0 -55 0 {lab=Vd}
N -55 0 -55 10 {lab=Vd}
N -290 40 -280 40 {lab=GND}
N -280 40 -280 70 {lab=GND}
N -290 70 -280 70 {lab=GND}
N -290 70 -290 110 {lab=GND}
N -55 40 -45 40 {lab=GND}
N -45 40 -45 70 {lab=GND}
N -55 70 -45 70 {lab=GND}
N -55 70 -55 110 {lab=GND}
N -105 -485 -95 -485 {lab=#net1}
N -290 -540 -290 -515 {lab=VPOS}
N -55 -540 280 -540 {lab=VPOS}
N 280 -540 280 -520 {lab=VPOS}
N -55 -540 -55 -515 {lab=VPOS}
N -290 -540 -55 -540 {lab=VPOS}
N -460 -157.5 -290 -157.5 {lab=VF1}
N -610 42.5 -610 60 {lab=GND}
N -610 40 -570 40 {lab=GND}
N -290 110 -55 110 {lab=GND}
N -145 -225 -105 -225 {lab=GND}
N -55 -157.5 60 -157.5 {lab=VF2}
N 60 -157.5 60 -150 {lab=VF2}
N 60 -92.5 60 -60 {lab=GND}
N -205 -485 -105 -485 {lab=#net1}
N 60 -60 100 -60 {lab=GND}
N 280 -165 320 -165 {lab=GND}
N -460 -97.5 -460 -65 {lab=GND}
N -460 -65 -420 -65 {lab=GND}
N -57.5 -485 -47.5 -485 {lab=VPOS}
N -47.5 -515 -47.5 -485 {lab=VPOS}
N -55 -515 -47.5 -515 {lab=VPOS}
N -300 -485 -287.5 -485 {lab=VPOS}
N -300 -515 -300 -485 {lab=VPOS}
N -300 -515 -290 -515 {lab=VPOS}
N 277.5 -490 290 -490 {lab=VPOS}
N 290 -520 290 -490 {lab=VPOS}
N 280 -520 290 -520 {lab=VPOS}
N -105 -485 -105 -437.5 {lab=#net1}
N 240 -490 240 -437.5 {lab=#net1}
N -612.5 -20 -570 -20 {lab=sub!}
N -55 -145 -55 -80 {lab=VF2}
N -55 -20 -55 0 {lab=Vd}
N 280 -412.5 352.5 -412.5 {lab=VREF}
N -735 30 -735 42.5 {lab=GND}
N -735 42.5 -610 42.5 {lab=GND}
N -610 40 -610 42.5 {lab=GND}
N -735 -50 -735 -30 {lab=VPOS}
N -735 -50 -700 -50 {lab=VPOS}
N -105 -437.5 240 -437.5 {lab=#net1}
N -205 -305 -205 -225 {lab=#net2}
N -205 -485 -205 -365 {lab=#net1}
N -250 -485 -205 -485 {lab=#net1}
N -145 -390 -145 -225 {lab=GND}
N -290 -157.5 -290 -0 {lab=VF1}
N 280 -412.5 280 -350 {lab=VREF}
N 280 -460 280 -412.5 {lab=VREF}
N 280 -290 280 -260 {lab=#net3}
N -55 -455 -55 -310 {lab=#net4}
N -55 -157.5 -55 -145 {lab=VF2}
N -55 -250 -55 -157.5 {lab=VF2}
N 280 -205 280 -165 {lab=GND}
N -290 -165 -290 -157.5 {lab=VF1}
N -195 -145 -55 -145 {lab=VF2}
N -195 -185 -195 -145 {lab=VF2}
N -155 -185 -155 -165 {lab=VF1}
N -290 -165 -155 -165 {lab=VF1}
N -290 -455 -290 -165 {lab=VF1}
N -460 -157.5 -460 -155 {lab=VF1}
N -460 -160 -460 -157.5 {lab=VF1}
C {sg13g2_pr/sg13_lv_nmos.sym} -310 40 0 0 {name=M1
l=2u
w=10u
ng=1
m=1
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_nmos.sym} -75 40 0 0 {name=M2
l=2u
w=10u
ng=1
m=12
model=sg13_lv_nmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} -270 -485 0 1 {name=M3
l=2u
w=10u
ng=1
m=8
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} -75 -485 0 0 {name=M4
l=2u
w=10u
ng=1
m=8
model=sg13_lv_pmos
spiceprefix=X
}
C {sg13g2_pr/sg13_lv_pmos.sym} 260 -490 0 0 {name=M5
l=2u
w=10u
ng=1
m=8
model=sg13_lv_pmos
spiceprefix=X
}
C {gnd.sym} -610 60 0 0 {name=l1 lab=GND}
C {lab_pin.sym} -55 95 0 0 {name=p1 sig_type=std_logic lab=GND}
C {lab_pin.sym} -120 -225 2 0 {name=p2 sig_type=std_logic lab=GND}
C {lab_pin.sym} 100 -60 2 0 {name=p3 sig_type=std_logic lab=GND}
C {lab_pin.sym} 305 -165 2 0 {name=p4 sig_type=std_logic lab=GND}
C {lab_pin.sym} -435 -65 2 0 {name=p5 sig_type=std_logic lab=GND}
C {lab_pin.sym} -612.5 -20 0 0 {name=p6 sig_type=std_logic lab=sub!}
C {lab_pin.sym} -290 -540 0 0 {name=p8 sig_type=std_logic lab=VPOS}
C {lab_pin.sym} -290 -180 0 0 {name=p7 sig_type=std_logic lab=VF1}
C {lab_pin.sym} -55 -177.5 2 0 {name=p9 sig_type=std_logic lab=VF2}
C {lab_pin.sym} 352.5 -412.5 2 0 {name=p10 sig_type=std_logic lab=VREF}
C {vsource.sym} -735 0 0 0 {name=V1 value=1.2 savecurrent=true}
C {lab_pin.sym} -700 -50 2 0 {name=p11 sig_type=std_logic lab=VPOS}
C {vsource.sym} -570 10 0 0 {name=V2 value=0 savecurrent=false}
C {simulator_commands_shown.sym} -772.5 -427.5 0 0 {
name=Libs_Ngspice
simulator=ngspice
only_toplevel=false
value="
.lib cornerMOSlv.lib mos_tt
.lib cornerMOShv.lib mos_tt
.lib cornerHBT.lib hbt_typ
.lib cornerRES.lib res_typ
.lib cornerCAP.lib cap_typ
"
      }
C {code_shown.sym} -905 -292.5 0 0 {name=SPICE only_toplevel=false value="
*.op
.dc V1 0.2 2 0.01
*.tran 10n 1u
.meas tran Pavg AVG v(VPOS)*i(V1)
.save i(V1)
.save V(VPOS)
.save V(VREF)
.save all
"}
C {res.sym} -205 -335 0 0 {name=R6
value=100k
footprint=1206
device=resistor
m=1}
C {capa.sym} -175 -390 3 0 {name=C1
m=1
value=1u
footprint=1206
device="ceramic capacitor"}
C {vcvs_limit.sym} -175 -225 3 0 {name=alimit1 gain=10000 lower_limit=0 upper_limit=30.2}
C {lab_wire.sym} -90 0 0 0 {name=p12 sig_type=std_logic lab=Vd}
C {vsource.sym} 280 -320 0 0 {name=V3 value=0 savecurrent=false}
C {vsource.sym} -55 -280 0 0 {name=V4 value=0 savecurrent=false}
C {sg13g2_pr/rhigh.sym} -460 -125 0 0 {name=R1
w=0.5e-6
l=200e-6
model=rhigh
body=sub!
spiceprefix=X
b=0
m=1
}
C {sg13g2_pr/rhigh.sym} 60 -120 0 0 {name=R2
w=0.5e-6
l=200e-6
model=rhigh
body=sub!
spiceprefix=X
b=0
m=1
}
C {sg13g2_pr/rhigh.sym} -55 -50 0 0 {name=R3
w=1e-6
l=20e-6
model=rhigh
body=sub!
spiceprefix=X
b=0
m=1
}
C {sg13g2_pr/rhigh.sym} 280 -230 0 0 {name=R4
w=1e-6
l=150e-6
model=rhigh
body=sub!
spiceprefix=X
b=0
m=1
}
