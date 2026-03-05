eliptic_filter_6th_order_netlist_template = '''********************************************
            *** AC ellipic filter teste  ***
            ********************************************

            ** Descrição de circuito
            Vin in 0 dc=0 ac=1
            Rs  in  n1 {Rs}
            C1  n1  0  {C1}
            L2  n1  n2 {L2}
            C2  n1  n2 {C2}
            C3  n2  0  {C3}
            L4  n2  n3 {L4}
            C4  n2  n3 {C4}
            C5  n3  0  {C5}
            RL  n3  0  {RL}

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

banpa_BGR_netlist_template_header = '''******************************
    *** Current DC sweep using a MOS device  ***
    ********************************************

    *********************************
    ************ Header *************
    *********************************

    ** IHP 130 nm library **
    .lib {pdk_models}/cornerMOSlv.lib mos_{corner_and_mismatch_MOS}
    .lib {pdk_models}/cornerRES.lib res_{corner_and_mismatch_RES}

    ** Common supplies
    Vcc VDD_master GND dc={Vcc_max_value}
    V2 sub! GND 0

    ** Common signals

    '''

banpa_BGR_netlist_template_one_reference = """
    *********************************
    *** {index} Voltage Reference ***
    *********************************
    XM3_{index} Vb_{index}   net1_{index} VDD_{index} VDD_{index} sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m={source_pmos_m}
    XM4_{index} vref_{index} net1_{index} VDD_{index} VDD_{index} sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m={source_pmos_m}
    XM5_{index} Va_{index}   net1_{index} VDD_{index} VDD_{index} sg13_lv_pmos w={source_pmos_w}u l={source_pmos_l}u ng=1 m={source_pmos_m}

    XM1_{index} Va_{index}   Va_{index}   GND GND sg13_lv_nmos w={diode_nmos_w}u l={diode_nmos_l}u ng=1 m={diode_nmos_m}
    XM2_{index} net2_{index} net2_{index} GND GND sg13_lv_nmos w={diode_nmos_w}u l={diode_nmos_l}u ng=1 m={N_times_diode_nmos_m}

    XR1_{index} GND          Va_{index}   sub! rppd w={R12_w}u l={R12_l}u m=1 b=0
    XR2_{index} GND          Vb_{index}   sub! rppd w={R12_w}u l={R12_l}u m=1 b=0
    XR3_{index} Vb_{index}   net2_{index} sub! rppd w={R3_w}u  l={R3_l}u m=1 b=0
    XR4_{index} GND          vref_{index} sub! rppd w={R4_w}u  l={R4_l}u m=1 b=0

    ** Opamp con filtro RC (GBW = 1 MHz)
    Bamp_{index} net4_{index} GND V=max(0, min(V(VDD_{index}), 1e4*(V(Vb_{index})-V(Va_{index}))))
    R5_{index}   net1_{index} net4_{index} 1k m=1
    C1_{index}   GND net1_{index} 10n m=1

    * References
    Vcc_{index} VDD_master VDD_{index} dc=0

    ** Saved signals for one reference
    .save v(vref_{index}) i(Vcc_{index})
    """

banpa_BGR_netlist_template_footer = """
    *********************************
    ************ Footer *************
    *********************************
    ** Simulator options
    .option filetype=ascii
    .end
    """