import pytest
import logging
import numpy as np
from spice.spice import SpiceInterface
import matplotlib.pyplot as plt

def test_spice_interface_set_netlist():
    spice = SpiceInterface()
    netlist_str = "* Test netlist"
    spice.set_netlist(netlist_str)
    assert spice.netlist == netlist_str

def test_spice_diode_nmos_ihp():
    spice = SpiceInterface()
    netlist_template = '''********************************************
            *** Current DC sweep using a MOS device  ***
            ********************************************
            ** IHP 130 nm library **
            .lib {pdk_models}/cornerMOSlv.lib mos_tt
            .lib {pdk_models}/cornerMOShv.lib mos_tt
            .lib {pdk_models}/cornerHBT.lib hbt_typ
            .lib {pdk_models}/cornerRES.lib res_typ
            .lib {pdk_models}/cornerCAP.lib cap_typ

            XM2 VPOS VPOS 0 0 sg13_lv_nmos w=0.13u l={L}u ng=1 m=1
            V1 VPOS 0 dc=1.2   
            
            .dc V1 0.2 1.2 0.1
            .save i(v1)
            .option temp=27 filetype=ascii 
            .end
            '''

    L = np.arange(1, 30, 1)
    print(L)
    N = len(L)
    Idd = np.zeros((N,))
    for i in range(len(L)):
        netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models, L=L[i])
        spice.set_netlist(netlist)  
        sim_data = spice.run_simulation(netlist, netlist_name='test_spice_diode_nmos_ihp')
        signal_dict = {'v(v-sweep)': None, 'i(v1)': None}
        spice.read_results(signal_dict)
        Vcc = signal_dict['v(v-sweep)']
        N, M = np.array(Vcc).shape
        Vcc = np.array(Vcc).reshape(N)
        #print(Vcc)
        Iv1 = -1*(signal_dict['i(v1)'])
        N, M = np.array(Iv1).shape
        Iv1 = np.array(Iv1).reshape(N)
        #print(Iv1)
        
        Idd[i] = np.interp(1, Vcc, Iv1)
    
    ############# Example of plotting results using matplotlib ###########
    plt.figure(figsize=(8, 4))
    plt.semilogy(L,Idd*1e6) 
    plt.xlabel('L (um)')
    plt.ylabel('Id (uA)')
    plt.title('Idd vs L for NMOS')
    plt.grid()
    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_with_nmos_ihp():
    spice = SpiceInterface()
    netlist_template = '''********************************************
            *** Current DC sweep using a MOS device  ***
            ********************************************
            ** IHP 130 nm library **
            .lib {pdk_models}/cornerMOSlv.lib mos_tt

            ** Sources
            Vdd D1 0 dc=0.8
            Vgs G1 0 dc=0.5

            ** Devices
            Xn1 D1 G1 0 0 sg13_lv_nmos w=0.13u l=50u m=1

            ** Analysis
            .dc Vgs 0 0.9 0.01

            ** Save drain current
            .save i(Vdd)

            ** Simulator options
            .option temp=27 filetype=ascii 
            .end
            '''

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models)
    spice.set_netlist(netlist)
    sim_data = spice.run_simulation(netlist, netlist_name='test_dc_sweep_with_nmos_ihp')

    signal_dict = {'v(v-sweep)': None, 'i(vdd)': None}
    spice.read_results(signal_dict)
    
    ############# Example of plotting results using matplotlib ###########
    plt.figure(figsize=(8, 4))
    plt.semilogy(signal_dict["v(v-sweep)"]*1e3,-1*signal_dict["i(vdd)"]*1e6) 
    plt.xlabel('Vgs (mV)')
    plt.ylabel('Id (uA)')
    plt.title('Drain current Vgs sweep')
    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_banpa_BGR():
    spice = SpiceInterface()
    netlist_template = '''******************************
            *** Current DC sweep using a MOS device  ***
            ********************************************
            ** IHP 130 nm library **
            .lib {pdk_models}/cornerMOSlv.lib mos_tt_mismatch
            *.lib {pdk_models}/cornerMOShv.lib mos_tt
            .lib {pdk_models}/cornerHBT.lib hbt_typ_mismatch
            .lib {pdk_models}/cornerRES.lib res_typ_mismatch
            .lib {pdk_models}/cornerCAP.lib cap_typ_mismatch

            XM1 VF1 VF1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=1
            XM2 net1 net1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=10
            XM3 VF1 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM4 VF2 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM5 VREF net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XR1 GND VF1 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR2 GND VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR3 net1 VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR4 GND VREF GND rppd w=0.5e-6 l=0.18u m=1 b=0
            
            Vcc VPOS GND dc=1.2
            
            R6 net2 net3 1k m=1
            C1 net2 GND 150p m=1
            alimit1 %vd( VF1 VF2 ) %vd( net3 GND ) alimit1
            .model alimit1 limit ( gain=1000 out_lower_limit=0 out_upper_limit=1.2 )

            .dc Vcc 0 1.2 0.01

            ** Save drain current
            .save v(VREF)

            ** Simulator options
            .option filetype=ascii
            .end
            '''

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models)
    spice.set_netlist(netlist)
    sim_data = spice.run_simulation(netlist, netlist_name='test_dc_sweep_banpa_BGR')

    signal_dict = {'v(v-sweep)': None, 'v(vref)': None}
    spice.read_results(signal_dict)

    print(signal_dict)
    
    ############# Example of plotting results using matplotlib ###########
    plt.figure(figsize=(8, 4))
    plt.semilogy(signal_dict["v(v-sweep)"]*1e3,signal_dict["v(vref)"]) 
    plt.xlabel('Vdd (mV)')
    plt.ylabel('Vref (V)')
    plt.title('Vref against Vdd sweep')
    plt.tight_layout()
    plt.show()

def test_spice_ac_sim_with_eliptic_filter():
    spice = SpiceInterface()
    netlist_template ='''********************************************
            *** AC ellipic filter teste  ***
            ********************************************

            ** Descrição de circuito 
            Vin in 0 dc=0 ac=1
            Rs  in  n1 1
            C1  n1  0  {C1value}
            L2  n1  n2 {L2value}
            C2  n1  n2 {C2value}
            C3  n2  0  1.486
            L4  n2  n3 1.1994 
            C4  n2  n3 0.0575
            C5  n3  0  0.6638
            RT  n3  0  1

            ** Exemplo de análise DC em decadas de corrente
            ** .ac dec <pontos_p_dec> <freq_i> <freq_f>
            .ac dec 1000 0.01 10

            ** Somente salvar o nó "n3". Como é teste .AC, ele salvará:
            ** ['frequency', 'REAL(v(n3))', 'IMAG(v(n3))', 'MAG(v(n3))', 'DB(v(n3))', 'PH(v(n3))']
            ** Os sinais salvos podem ser consultados com "print(d._data_col_names)" (ver abaixo)
            .save v(n3)

            ** Opções do simulador, temperatura e formato do .raw
            .option temp=27 filetype=ascii 
            .end'''
    
    C1value = 0.6981
    L2value = 1.2560
    C2value = 0.0214

    netlist = spice.format_netlist(netlist_template, C1value=C1value, L2value=L2value, C2value=C2value)
    spice.set_netlist(netlist)

    sim_data = spice.run_simulation(netlist, netlist_name='test_ac_sim_with_eliptic_filter')

    signal_dict = {'frequency': None, 'DB(v(n3))': None}
    spice.read_results(signal_dict)

    plt.figure(figsize=(8, 4))
    plt.semilogx(signal_dict["frequency"], signal_dict["DB(v(n3))"]) 
    plt.xlabel('Freq (Hz)')
    plt.ylabel('Output (dB)')
    plt.title('Elliptic Filter')
    plt.tight_layout()
    plt.show()

def test_spice_ac_analysis_given():
    spice = SpiceInterface()
    netlist_template ='''********************************************
            *** AC ellipic filter teste  ***
            ********************************************

            ** Descrição de circuito 
            Vin in 0 dc=0 ac=1
            Rs  in  n1 1
            C1  n1  0  {C1value}
            L2  n1  n2 {L2value}
            C2  n1  n2 {C2value}
            C3  n2  0  1.486
            L4  n2  n3 1.1994 
            C4  n2  n3 0.0575
            C5  n3  0  0.6638
            RT  n3  0  1

            ** Somente salvar o nó "n3". Como é teste .AC, ele salvará:
            ** ['frequency', 'REAL(v(n3))', 'IMAG(v(n3))', 'MAG(v(n3))', 'DB(v(n3))', 'PH(v(n3))']
            ** Os sinais salvos podem ser consultados com "print(d._data_col_names)" (ver abaixo)
            .save v(n3)

            ** Opções do simulador, temperatura e formato do .raw
            .option temp=27 filetype=ascii 
            .end'''

    analysis = ".ac dec 1000 0.01 10"
    
    C1value = 0.6981
    L2value = 1.2560
    C2value = 0.0214

    netlist = spice.format_netlist(netlist_template, C1value=C1value, L2value=L2value, C2value=C2value)
    spice.set_netlist(netlist)

    sim_data = spice.run_simulation(netlist, netlist_name='test_ac_sim_with_eliptic_filter', analysis=analysis)

    signal_dict = {'frequency': None, 'DB(v(n3))': None}
    spice.read_results(signal_dict)

    plt.figure(figsize=(8, 4))
    plt.semilogx(signal_dict["frequency"], signal_dict["DB(v(n3))"]) 
    plt.xlabel('Freq (Hz)')
    plt.ylabel('Output (dB)')
    plt.title('Elliptic Filter')
    plt.tight_layout()
    plt.show()

def test_spice_montecarlo():
    spice = SpiceInterface()
    netlist_template = '''******************************
        *** Current DC sweep using a MOS device  ***
        ********************************************
        ** IHP 130 nm library **
        .lib {pdk_models}/cornerMOSlv.lib mos_{corner_and_mismatch}

        ** Sources
        Vdd D1 0 dc=1.2
        Vgs G1 0 dc=0.5

        ** Devices
        Xn1 D1 G1 0 0 sg13_lv_nmos w=0.5u l=0.13u m=1

        ** Save drain current
        .save i(Vdd)

        ** Simulator options
        .option temp=27 filetype=ascii 
        .end'''

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models, corner_and_mismatch='tt_mismatch')
    
    analysis = "dc Vgs 0.2 1.2 0.01"
    monte = 100

    spice.set_netlist(netlist)
    sim_data = spice.run_montecarlo_simulation(netlist, netlist_name='test_dc_sweep_with_nmos_ihp_montecarlo', analysis=analysis, monte=monte)

    signal_dict = {'v(v-sweep)': [], 'i(vdd)': []}
    spice.read_results_montecarlo(signal_dict, monte)

    Vgs = signal_dict['v(v-sweep)']
    Id = signal_dict['i(vdd)']

    # Plot ID vs Vgs
    print("Plotting Monte Carlo Results...")
    plt.figure(figsize=(6, 4))
    for i in range(monte):
        plt.semilogy(Vgs[i]*1e3,-1*Id[i]*1e6)
    plt.xlabel('Vgs (mV)')
    plt.ylabel('Id (uA)')
    plt.title('NMOS drain current vs Vgs')

    # Plot Histogram at Vgs_0 = 0.4
    Vgs_0 = 0.4
    Id_400mV = np.zeros(monte)
    for i in range(monte):
        idx = np.argmax(Vgs[i] >= Vgs_0)
        Id_400mV[i] = Id[i][idx]
    plt.figure(figsize=(6, 4))
    plt.hist(Id_400mV*1e6)
    plt.xlabel('Id (uA)')
    plt.ylabel('Ocurrences')
    plt.title('Id behavior at Vgs = 400 mV')

    # Display average and standard deviations
    print("Average "+str(np.mean(Id_400mV*1e6))+" uA")
    print("Standard deviation "+str(np.std(Id_400mV*1e6))+" uA")

    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_banpa_BGR_montecarlo():
    spice = SpiceInterface()
    netlist_template = '''******************************
            *** Current DC sweep using a MOS device  ***
            ********************************************
            ** IHP 130 nm library **
            .lib {pdk_models}/cornerMOSlv.lib mos_tt_mismatch
            *.lib {pdk_models}/cornerMOShv.lib mos_tt
            .lib {pdk_models}/cornerHBT.lib hbt_typ_mismatch
            .lib {pdk_models}/cornerRES.lib res_typ_mismatch
            .lib {pdk_models}/cornerCAP.lib cap_typ_mismatch

            XM1 VF1 VF1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=1
            XM2 net1 net1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=10
            XM3 VF1 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM4 VF2 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM5 VREF net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XR1 GND VF1 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR2 GND VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR3 net1 VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR4 GND VREF GND rppd w=0.5e-6 l=0.18u m=1 b=0
            
            Vcc VPOS GND dc=1.2
            
            R6 net2 net3 1k m=1
            C1 net2 GND 150p m=1
            alimit1 %vd( VF1 VF2 ) %vd( net3 GND ) alimit1
            .model alimit1 limit ( gain=1000 out_lower_limit=0 out_upper_limit=1.2 )

            ** Save drain current
            .save v(VREF)

            ** Simulator options
            .option filetype=ascii
            .end
            '''

    analysis = "dc Vcc 0.1 1.2 0.1"
    monte = 27

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models)
    spice.set_netlist(netlist)
    sim_data = spice.run_montecarlo_simulation(netlist, netlist_name='test_dc_sweep_banpa_BGR_montecarlo', analysis=analysis, monte=monte)

    signal_dict = {'v(v-sweep)': [], 'v(vref)': []}
    spice.read_results_montecarlo(signal_dict, monte)

    Vcc = signal_dict['v(v-sweep)']
    Vref = signal_dict['v(vref)']

    # Plot ID vs Vgs
    print("Plotting Monte Carlo Results...")
    plt.figure(figsize=(6, 4))
    for i in range(monte):
        plt.semilogy(Vcc[i],Vref[i])
    plt.xlabel('Vcc (V)')
    plt.ylabel('Vref (V)')
    plt.title('Vref vs Vcc')

    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_temp_banpa_BGR_montecarlo():
    spice = SpiceInterface()
    netlist_template = '''******************************
            *** Current DC sweep using a MOS device  ***
            ********************************************
            ** IHP 130 nm library **
            .lib {pdk_models}/cornerMOSlv.lib mos_tt_mismatch
            *.lib {pdk_models}/cornerMOShv.lib mos_tt
            .lib {pdk_models}/cornerHBT.lib hbt_typ_mismatch
            .lib {pdk_models}/cornerRES.lib res_typ_mismatch
            .lib {pdk_models}/cornerCAP.lib cap_typ_mismatch

            XM1 VF1 VF1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=1
            XM2 net1 net1 GND GND sg13_lv_nmos w=1.8u l=0.18u ng=1 m=10
            XM3 VF1 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM4 VF2 net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XM5 VREF net2 VPOS VPOS sg13_lv_pmos w=3.6u l=0.18u ng=1 m=1
            XR1 GND VF1 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR2 GND VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR3 net1 VF2 GND rppd w=0.5e-6 l=0.18u m=1 b=0
            XR4 GND VREF GND rppd w=0.5e-6 l=0.18u m=1 b=0
            
            Vcc VPOS GND dc=1.2
            
            R6 net2 net3 1k m=1
            C1 net2 GND 150p m=1
            alimit1 %vd( VF1 VF2 ) %vd( net3 GND ) alimit1
            .model alimit1 limit ( gain=1000 out_lower_limit=0 out_upper_limit=1.2 )

            ** Save drain current
            .save v(VREF)

            ** Simulator options
            .option filetype=ascii
            .end
            '''

    analysis = "dc temp -25 125 5"
    monte = 27

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models)
    spice.set_netlist(netlist)
    sim_data = spice.run_montecarlo_simulation(netlist, netlist_name='test_dc_sweep_banpa_BGR_montecarlo', analysis=analysis, monte=monte)

    signal_dict = {'temp-sweep': [], 'v(vref)': []}
    spice.read_results_montecarlo(signal_dict, monte)

    Temp = signal_dict['temp-sweep']
    print(Temp)
    Vref = signal_dict['v(vref)']
    print(Vref)

    # Plot ID vs Vgs
    print("Plotting Monte Carlo Results...")
    plt.figure(figsize=(6, 4))
    for i in range(monte):
        plt.plot(Temp[i],Vref[i])
    plt.xlabel('Temp (°C)')
    plt.ylabel('Vref (V)')
    plt.title('Vref vs Temp')

    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_temp_banpa_BGR_netlist_S():
    spice = SpiceInterface()
    netlist_template = '''** sch_path: /home/caduser/shared/schem_VR.sch
        **.subckt schem_VR
        .lib {pdk_models}/cornerMOSlv.lib mos_tt
        .lib {pdk_models}/cornerRES.lib res_typ

        .dc V1 0.5 1.2 0.05

        XM1 Vb net1 VDD VDD sg13_lv_pmos w=10u l=2u ng=1 m=8
        XM2 net3 net1 VDD VDD sg13_lv_pmos w=10u l=2u ng=1 m=8
        XM3 Va net1 VDD VDD sg13_lv_pmos w=10u l=2u ng=1 m=8
        XR1 GND Va sub! rhigh w=500n l=200u m=1 b=0
        XR2 GND Vb sub! rhigh w=500n l=200u m=1 b=0
        XM4 Va Va GND GND sg13_lv_nmos w=10u l=2u ng=1 m=1
        XM5 net2 net2 GND GND sg13_lv_nmos w=10u l=2u ng=1 m=12
        XR3 Vb net2 sub! rhigh w=1u l=20u m=1 b=0
        XR4 GND net3 sub! rhigh w=1u l=150u m=1 b=0

        V1 VDD GND 1

        E1 net4 GND Vb Va 100000
        R5 net1 net4 100k m=1
        C1 GND net1 1u m=1

        ** Save drain current
        .save v(net3)
        **.ends
        .GLOBAL GND
        .end

        '''

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models)
    spice.set_netlist(netlist)
    sim_data = spice.run_simulation(netlist, netlist_name='test_dc_sweep_banpa_BGR')

    signal_dict = {'v(v-sweep)': None, 'v(net3)': None}
    spice.read_results(signal_dict)

    print(signal_dict)

    
    ############# Example of plotting results using matplotlib ###########
    plt.figure(figsize=(8, 4))
    plt.semilogy(signal_dict["v(v-sweep)"]*1e3,signal_dict["v(net3)"]) 
    plt.xlabel('Vdd (mV)')
    plt.ylabel('Vref (V)')
    plt.title('Vref against Vdd sweep')
    plt.tight_layout()
    plt.show()

def test_spice_dc_sweep_temp_banpa_BGR_netlist_S_mod():
    spice = SpiceInterface()
    netlist_template = '''******************************
        *** Current DC sweep using a MOS device  ***
        ********************************************
        ** IHP 130 nm library **
        .lib {pdk_models}/cornerMOSlv.lib mos_tt
        .lib {pdk_models}/cornerRES.lib res_typ

        XM3 Vb net1 VDD VDD sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m=8
        XM4 vref net1 VDD VDD sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m=8
        XM5 Va net1 VDD VDD sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m=8
        
        XM1 Va Va GND GND sg13_lv_nmos w={diode_nmos_w}u l={diode_nmos_l}u ng=1 m=1
        XM2 net2 net2 GND GND sg13_lv_nmos w={diode_nmos_w}u l={diode_nmos_l}u ng=1 m={N}

        XR1 GND Va sub! rhigh w={R12_w}u l={R12_l}u m=1 b=0
        XR2 GND Vb sub! rhigh w={R12_w}u l={R12_l}u m=1 b=0
        XR3 Vb net2 sub! rhigh w={R3_w}u l={R3_l}u m=1 b=0
        XR4 GND vref sub! rhigh w={R4_w}u l={R4_l}u m=1 b=0
        
        Vcc VDD GND dc={Vcc_value}

        ** Save drain current
        .save v(vref) i(Vcc) v(net4)
        
        **E1 net4 GND Vb Va 100000
        Bamp net4 GND V=max(0, min(V(VDD), 1e4*(V(Vb)-V(Va))))
        R5 net1 net4 1k m=1
        C1 net1 GND 10n m=1

        ** Simulator options
        .option filetype=ascii
        .end'''

    analysis = "dc Vcc 0.4 2 0.1"
    monte = 2

    netlist = spice.format_netlist(netlist_template, pdk_models=spice.pdk_models,
                                    diode_nmos_w= 10.0,
                                    diode_nmos_l= 2.0,
                                    N = 12,
                                    source_pmos_w= 2.0,
                                    source_pmos_l= 10.0,
                                    R12_w= 0.5,
                                    R12_l= 200.0,
                                    R3_w= 1.0,
                                    R3_l= 20.0,
                                    R4_w= 1.0,
                                    R4_l= 100.0,
                                    Vcc_value= 1.0)
    spice.set_netlist(netlist)
    sim_data = spice.run_montecarlo_simulation(netlist, netlist_name='test_dc_sweep_banpa_BGR_montecarlo', analysis=analysis, monte=monte)
    signal_dict = {'v(v-sweep)': [], 'v(vref)': [], 'v(net4)': []}
    spice.read_results_montecarlo(signal_dict, monte)

    Vcc = signal_dict['v(v-sweep)']
    Vref = signal_dict['v(vref)']
    Vnet4 = signal_dict['v(net4)']

    # Plot ID vs Vgs
    print("Plotting Monte Carlo Results...")
    plt.figure(figsize=(6, 4))
    for i in range(monte):
        plt.plot(Vcc[i],Vref[i])
    plt.xlabel('Vcc (V)')
    plt.ylabel('Vref (V)')
    plt.title('Vref vs Vcc')

    # Plot ID vs Vgs
    print("Plotting Monte Carlo Results...")
    plt.figure(figsize=(6, 4))
    for i in range(monte):
        plt.plot(Vcc[i],Vnet4[i])
    plt.xlabel('Vcc (V)')
    plt.ylabel('VNet4 (V)')
    plt.title('net4 vs Vcc')

    plt.tight_layout()
    plt.show()