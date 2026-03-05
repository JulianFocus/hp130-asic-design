import numpy as np
import matplotlib.pyplot as plt
import logging
import sys
from scipy import signal
import os
import glob
import platform
import re
import os
from circuits.components import *
from extra_packages.decida_modified.Data import Data

spice_logger = logging.getLogger(__name__)
spice_logger.setLevel(logging.INFO)   # or INFO, WARNING, etc.

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)
handler.setFormatter(formatter)

class SpiceInterface:
    def __init__(self, ngspice_bin_path ='/usr/local/bin'):
        self.ngspice_bin_path = ngspice_bin_path
        self.pdk_root = os.getenv("PDK_ROOT")
        self.pdk = os.getenv("PDK")
        self.pdk_models = f'{self.pdk_root}/{self.pdk}/libs.tech/ngspice/models'

        self.netlist = ''
        self.sim_data = None

    def set_pdk_models(self, pdk_root, pdk):
        self.pdk_root = pdk_root
        self.pdk = pdk
        self.pdk_models = f'{self.pdk_root}/{self.pdk}/libs.tech/ngspice/models'

    def set_netlist(self, netlist_str):
        self.netlist = netlist_str

    def get_netlist(self):
        return self.netlist

    def format_netlist(self, netlist_template, **kwargs):
        try:
            result = netlist_template.format(**kwargs)

            unresolved = re.findall(r"{[^}]+}", result)
            if unresolved:
                raise ValueError(f"Unresolved placeholders: {unresolved}")

        except KeyError as e:
            raise ValueError(f"Missing netlist parameter: {e.args[0]}") from None

        return result

    def run_simulation(self, netlist, netlist_name = os.path.splitext(os.path.basename(__file__))[0]):
        ################ Ngspice simulation (DO NOT MODIFY) ##################
        ######################################################################

        #netlist use the same name as the .py file
        netlistname = netlist_name
        #create netlist and results folders if not exist
        # TODO: Verify that where this are created and correct them, also initialize it in the interface initialization
        # TODO: Add custom names.
        os.makedirs('netlists', exist_ok=True)
        os.makedirs('results', exist_ok=True)
        #create simulation netlist in folder
        net_file = open('netlists/'+netlistname+'.sp', "w")
        net_file.write(self.netlist)
        net_file.close()
        #run ngspice simulation
        self.cleanresults(netlistname) # clean preview results
        self.run(netlistname,self.ngspice_bin_path) # run simulation
        self.sim_data = Data() 
        rawname = "results/"+netlistname+".raw" # name of .raw file
        self.sim_data.read_nutmeg(rawname) # get data from .raw in "Data" type variable 
        ######################################################################
        ######################################################################

        spice_logger.debug(f'Simulation of {netlistname} completed.')
        spice_logger.debug(f"Stored signals {self.sim_data._data_col_names}")

        return self.sim_data

    def run_montecarlo_simulation(self, netlist, netlist_name = os.path.splitext(os.path.basename(__file__))[0], analysis=None, monte=100):
        if analysis is None:
            raise ValueError("Analysis type must be specified for Monte Carlo simulation.")

        #netlist use the same name as the .py file
        netlistname = netlist_name
        #create netlist and results folders if not exist
        os.makedirs('netlists', exist_ok=True)
        os.makedirs('results', exist_ok=True)
        #create simulation netlist in folder
        net_file = open('netlists/'+netlistname+'.sp', "w")
        net_file.write(netlist)
        net_file.close()
        net_file = open('netlists/'+netlistname+'_monte_control'+'.sp', "w")
        monte_control = self.monte_ng_control(netlistname,analysis,monte)
        net_file.write(monte_control)
        net_file.close()
        self.cleanresults(netlistname)
        self.run(netlistname+'_monte_control',self.ngspice_bin_path)
        self.raws = []
        for i in range(monte):
            self.raws.append(Data())
            rawname = "results/"+netlistname+"_{0:1.0f}.raw".format(i+1)
            #leitura do resultado raw na pasta results
            self.raws[-1].read_nutmeg(rawname)
        pass

    def read_results(self, signal_dict):
        for signal_name, _ in signal_dict.items():
            signal_dict[signal_name] = self.getDataSignal(self.sim_data, signal_name, 'ngspice')

    def read_results_montecarlo(self, signal_dict, monte=100):
        for i in range(monte):
            for signal_name, _ in signal_dict.items():
                signal_dict[signal_name].append(self.getDataSignal(self.raws[i], signal_name, 'ngspice'))

    def run(self, netlistname="netlist",dir=''):
        if (platform.system() == 'Windows'):
            os_name = 'Windows'
        elif (platform.system() == 'Linux'):
            os_name = 'Linux'
        else:
            os_name = False
            print('PYNG ERROR: No operational system found by platform.system().')
        application_path = '.'
        if glob.glob(dir+"/hspice*") != []:
            simulator ='hspice'
        elif glob.glob(dir+"/ngspice*") != []:
            simulator ='ngspice'
        else:
            print('PYNG ERROR: Please, check the simulator path.')
        # remove all result files with the name "netlistname"
        if os_name == 'Windows':
            remove = 'DEL /F /S /Q /A "{0}\\results\\{1}*"'.format(application_path,netlistname)
            input = "{0}\\netlists\\{1}.sp".format(application_path,netlistname)
            output = "{0}\\results\\{1}".format(application_path,netlistname)
            os.system(remove+' > nul')
        elif os_name == 'Linux':
            os.system('rm -rf {0}/results/{1}*'.format(application_path,netlistname))
            input = "{0}/netlists/{1}.sp".format(application_path,netlistname)
            output = "{0}/results/{1}".format(application_path,netlistname)
        # execute the simulation command
        if simulator == 'hspice':
            command = "{0} -i {1} -o {2}".format(dir+'/hspice',input,output)
        if simulator == 'ngspice':
            command = "{0} -b -r {1}.raw -o {1}.txt {2}".format(dir+'/ngspice',output,input)
            #print(command)
        try: 
            if os_name == 'Windows':
                os.system(command+' > nul')
            elif os_name == 'Linux':
                os.system(command+' > /dev/null')
        except:
            print('Simulation command error.')
            return
        return simulator

    def cleanresults(self, netlistname="netlist"):
        if (platform.system() == 'Windows'):
            os_name = 'Windows'
        elif (platform.system() == 'Linux'):
            os_name = 'Linux'
        else:
            os_name = False
        application_path = '.'
        #remove all result files with the name "netlistname" 
        if os_name == 'Windows':
            remove = 'DEL /F /S /Q /A "{0}\\results\\{1}*"'.format(application_path,netlistname)
            os.system(remove+' > nul')
        elif os_name == 'Linux':
            os.system(f'rm -r {application_path}/results/{netlistname}*')

    def getDataNames(self, data):
        names = []
        for n in data._data_col_names:
            names.append(n)
        print(names)
        if (data._sweep_dim > 0):   
            names.append(data._sweep_name)
            return names
        else:  
            return names

    def getDataSignal(self, data, signal="signal_name",simulator='hspice',sweepDim=0):
    # ngspice need to provide the dimension of the sweep by subtuting the default value data._sweep_dim
        if simulator == 'hspice':
            names = data._data_col_names
            if (data._sweep_dim > 0):  
                ax = int(np.ceil(len(data._data_array[:,1])/data._sweep_dim))
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(ax,data._sweep_dim),'F')
                    return data_out
                elif (signal == data._sweep_name):
                    data_out = data._sweep_data*ax
                    data_out = np.reshape(data_out,(ax,data._sweep_dim),'C')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False 
            else:
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(len(data._data_array[:,1]),1),'F')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False
        if simulator == 'ngspice':
            names = data._data_col_names
            if (sweepDim > 0):  
                ax = int(np.ceil(len(data._data_array[:,1])/sweepDim))
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(ax,sweepDim),'F')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False 
            else:
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(len(data._data_array[:,1]),1),'F')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False
        if simulator == 'Xyce':
            names = data._data_col_names
            if (sweepDim > 0):  
                ax = int(np.ceil(len(data._data_array[:,1])/sweepDim))
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(ax,sweepDim),'F')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False 
            else:
                if (signal in names):    
                    data_out = data._data_array[:,names.index(signal)]
                    data_out = np.reshape(data_out,(len(data._data_array[:,1]),1),'F')
                    return data_out
                else:
                    print(signal+" signal does not exist.")
                    return False

    def fix_raw(self, rawname):
        #Essa funcao somente resolve o problema "No. Points: 0" no sweep dc do ngspice
        with open(rawname) as f:
            content = f.read()
            if 'No. Points: 0' in content: 
                content_list = content.splitlines()
                print(content_list)
                var_tex = content_list[4] #number of variables are in the 4th line
                n_vars = [float(s) for s in var_tex.split() if s.isdigit()]
                start_values = content_list.index('Values:')
                n_points = float(len(content_list[(start_values+1):]))/n_vars[0]
                f.close()
                #content_list[5] = 'No. Points: '+str(int(n_points)) 
                #print(content_list)
                a_file = open(rawname, "r")
                list_of_lines = a_file.readlines()
                list_of_lines[5] = 'No. Points: '+str(int(n_points))+'\n'
                a_file = open(rawname, "w")
                a_file.writelines(list_of_lines)
                a_file.close()


    def monte_ng_control(self, netlistname,analysis,monte):
        return f'''
    * *******************************************************
    * Perform Monte Carlo simulation in ngspice
    * edit 'setcs sourcepath' for your path to circuit file
    * *******************************************************
    .options seed=random
    .control
        let mc_runs = {monte}  $ number of runs for monte carlo
        let run = 1             $ number of the actual run
        define gauss(nom, var, sig) (nom + (nom*var)/sig * sgauss(0))
        define agauss(nom, avar, sig) (nom + avar/sig * sgauss(0))

        * run the simulation loop
        dowhile run <= mc_runs
            * without the reset switch there is some strange drift
            * towards lower and lower frequencies
            set run = $&run               $ create a variable from the vector
            *setseed $run                  $ set the rnd seed value to the loop index

            if run = 1
                source $inputdir/../netlists/{netlistname}.sp        $ load the circuit once from file, including model data
            else
                mc_source                  $ re-load the circuit from internal storage
            end

            ******** Analysis *********
            {analysis}
            
            write $inputdir/../results/{netlistname}_{{$run}}.raw     $ write each sim output to its own rawfile

            destroy all                   $ delete all output vectors
            let run = run + 1             $ increase loop counter
        end
        quit
    .endc
    .end
    '''
