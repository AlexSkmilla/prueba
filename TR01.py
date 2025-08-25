import csv
from datetime import datetime
import sys
from inventree.api import InvenTreeAPI
from inventree.company import SupplierPart
from requests.exceptions import HTTPError
from datetime import datetime 
from inventree.part import Part
import json
import os
import sys


#Obtenemos la ruta actual del directorio para leer/escribir sin errores los archivos
rutaActual = os.getcwd()

#apertura del archivo "config.json"
try:
    with open(f"{rutaActual}\\config.json","r") as documento:
        claves = json.load(documento)

        rutaServidor = claves["Host"]
        miToken = claves["Token"]
except:
    print("hubo un problema al cargar las configuraciones")
    print("Presione cualquier tecla para cerrar el programa")
    if input('Escriba "s" para salir del programa: ') == "s":
        sys.exit()  
else:
    print("Se cargaron correctamente las configuraciones")


    #definiendo la api y realizndo la conexión con el servidor
try:
    api = InvenTreeAPI(rutaServidor,token=miToken)
except:
    print("Hubo un error al conectar con el servidor")
    if input('Escriba "s" para salir del programa: ') == "s":
        sys.exit()
else:
    print("Se ha conectado correctamente con el servidor")


        #variable de error especifico que ignoraremos
errorSimilitudSku = "The fields part, supplier, SKU must make a unique set."

        #obteniendo y formateo de fecha y hora
tiempo = datetime.now()
fechayHora = f"{tiempo.year}/{tiempo.month}/{tiempo.day}-{tiempo.hour}:{tiempo.minute}:{tiempo.second}"


nombreReporte = f"Reporte_{tiempo.year}-{tiempo.month}-{tiempo.day}_{tiempo.hour}-{tiempo.minute}-{tiempo.second}.csv"


Encabezados = [
                        "Fecha y hora",
                        "NP Audimex",
                        "NP Proveedor",
                        "ID proveedor",
                        "Estatus",
                        "Contexto"
                        ]



#sequencia

#habilitar lectura y escritura de archivos
try:
    print("Buscando archivo de lectura")
    with open(f"{rutaActual}\\plantilla_TR01.csv","r",newline="") as documento, open(f"{rutaActual}\\{nombreReporte}",mode="w",newline="") as nuevoDocumento:
        print("Archivo de lectura encontrado")
        lectura = csv.DictReader(documento)
        escritura = csv.DictWriter(nuevoDocumento,fieldnames= Encabezados)
        escritura.writeheader()
        total = 0
        perdidas = 0
                
                
        print("Comenzando lectura de piezas")
        for linea in lectura:
            print(f"obteniendo datos de la pieza: {linea['NP Audimex']}")
            try: 
                parte = Part.list(api, name_regex = linea["NP Audimex"])
            except:
                print(f"Ocurrio un error al obtener datos de: {linea["NP Audimex"]}")

            print(f"Se obtuvieron exitosamente datos de la pieza: {linea['NP Audimex']}")

            total += 1
            datosCompletosPieza = linea["ID Proveedor"] != "" and linea["NP Audimex"] != "" and linea["NP Proveedor"] != ""
                    
            print("Revisando parametros de pieza")
                    
            if datosCompletosPieza:
                try:
                    print("Subiendo pieza al servidor")
                    SupplierPart.create(
                                        api,
                                        {
                                        "part": parte[0].pk,
                                        "supplier": linea["ID Proveedor"],
                                        "SKU": linea["NP Proveedor"]
                                        })
                        
                except HTTPError as http_err:
                    if errorSimilitudSku in http_err.args[0]["body"]:          
                        print(f"Numero de parte {linea["NP Audimex"]}, procesado con exito")
                        escritura.writerow({
                                            "Fecha y hora": fechayHora,
                                            "NP Audimex": linea["NP Audimex"],
                                            "NP Proveedor":linea["NP Proveedor"],
                                            "ID proveedor":linea["ID Proveedor"],
                                            "Estatus": "OK",
                                            "Contexto": "Subido con exito" 
                                            })
                    else:
                        print(f"Numero de parte: {linea["NP Audimex"]}, no fue procesado")
                        escritura.writerow({
                                            "Fecha y hora": fechayHora,
                                            "NP Audimex":linea["NP Audimex"],
                                            "NP Proveedor":linea["NP Proveedor"],
                                            "ID proveedor":linea["ID Proveedor"],
                                            "Estatus": "NOK",
                                            "Contexto": http_err.args[0]["body"] 
                                            })
                else:
                    print(f"Numero de parte {linea["NP Audimex"]}, procesado con exito")
                    escritura.writerow({
                                        "Fecha y hora": fechayHora,
                                        "NP Audimex": linea["NP Audimex"],
                                        "NP Proveedor":linea["NP Proveedor"],
                                        "ID proveedor":linea["ID Proveedor"],
                                        "Estatus": "OK",
                                        "Contexto": "Subido con exito" 
                                        })
                            
            else:
                perdidas += 1
                continue
                
        escritura.writerow({
                            "Fecha y hora":"Resultados:",
                            "NP Audimex": f"No. de partes no registradas: {perdidas}",
                            "NP Proveedor": f"No. de partes totales: {total}"
                            })
except:
    print("Archvio de lectura no encontrado")
    if input('Escriba "s" para salir del programa: ') == "s":
        sys.exit()

print(f"Los numeros de parte se han registrado en el archivo: {nombreReporte}")
input('Escriba "s" para salir del programa: ')