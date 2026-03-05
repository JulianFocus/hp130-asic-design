v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
B 2 -600 -1280 200 -880 {flags=graph
y1=0
y2=2
ypos1=0
ypos2=2
divy=5
subdivy=1
unity=1
x1=0
x2=1e-08
divx=5
subdivx=1
xlabmag=1.0
ylabmag=1.0
node=""
color=""
dataset=-1
unitx=1
logx=0
logy=0
}
B 2 260 -270 1060 130 {flags=graph
y1=0
y2=1
ypos1=0
ypos2=2
divy=5
subdivy=1
unity=1
x1=0
x2=1e-08
divx=5
subdivx=1
xlabmag=1.0
ylabmag=1.0
node="vout
vin"
color="7 12"
dataset=-1
unitx=1
logx=0
logy=0
}
N -70 0 -70 20 {lab=vin}
N -70 -0 -30 -0 {lab=vin}
N -70 80 -70 100 {lab=GND}
N 30 -0 180 0 {lab=vout}
N 180 0 180 20 {lab=vout}
N 180 80 180 100 {lab=GND}
C {res.sym} 0 0 1 0 {name=R1
value=1k
footprint=1206
device=resistor
m=1}
C {capa.sym} 180 50 0 0 {name=C1
m=1
value=1p
footprint=1206
device="ceramic capacitor"}
C {gnd.sym} 180 100 0 0 {name=l1 lab=GND}
C {gnd.sym} -70 100 0 0 {name=l2 lab=GND}
C {vsource.sym} -70 50 0 0 {name=Vin value="PULSE(0 1 0.5n 100p 100p 1n 2n 10)" savecurrent=false}
C {lab_wire.sym} -60 0 0 0 {name=p1 sig_type=std_logic lab=vin}
C {lab_wire.sym} 180 0 0 0 {name=p2 sig_type=std_logic lab=vout}
C {code_shown.sym} -240 30 0 0 {name=s1 only_toplevel=false value="
.tran 100p 10n
.save all
"}
C {launcher.sym} 320 160 0 0 {name=h5
descr="load waves (press ctrl + left click)" 
tclcommand="xschem raw_read $netlist_dir/RC-circuit.raw tran"
}
