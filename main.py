"""
Sistema de Gestión Veterinaria - ES3
Con Autenticación y Consumo de API de Indicadores Económicos
Mauricio Bustamante - INACAP
"""

import os
from datetime import datetime, date
from database import test_connection
from dao import ClienteDAO, MascotaDAO, VeterinarioDAO, CitaDAO, UsuarioDAO, IndicadorDAO
from models import Cliente, Mascota, Veterinario, Cita, Usuario, ConsultaIndicador
from services.auth_service import AuthService
from services.api_service import APIService

# Variable global para el usuario autenticado
usuario_actual = None

def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")

def pausar():
    input("\nPresione ENTER para continuar...")

# ============================================
# SISTEMA DE LOGIN
# ============================================

def mostrar_login():
    """Pantalla de login del sistema"""
    global usuario_actual
    
    while True:
        limpiar_pantalla()
        print("=" * 50)
        print("SISTEMA DE GESTIÓN VETERINARIA - ES3")
        print("Mauricio Bustamante - INACAP")
        print("=" * 50)
        print("\n=== INICIAR SESIÓN ===\n")
        
        username = input("Usuario: ")
        if not username:
            print("✗ Debe ingresar un usuario")
            pausar()
            continue
        
        password = input("Contraseña: ")
        if not password:
            print("✗ Debe ingresar una contraseña")
            pausar()
            continue
        
        print("\n🔐 Autenticando...")
        usuario = AuthService.login(username, password)
        
        if usuario:
            usuario_actual = usuario
            print(f"✓ Bienvenido/a {usuario.nombre}!")
            print(f"  Rol: {usuario.rol}")
            pausar()
            return True
        else:
            print("✗ Usuario o contraseña incorrectos")
            pausar()

# ============================================
# MENÚS DE INDICADORES ECONÓMICOS (ES3)
# ============================================

def mostrar_indicadores_disponibles():
    """Muestra los indicadores disponibles"""
    print("\n=== INDICADORES DISPONIBLES ===")
    for codigo, nombre in APIService.INDICADORES.items():
        print(f"  {codigo.upper():<6} - {nombre}")
    print()

def consultar_indicador_actual():
    """Consulta el valor actual de un indicador"""
    limpiar_pantalla()
    print("=== CONSULTAR INDICADOR ACTUAL ===\n")
    
    mostrar_indicadores_disponibles()
    
    codigo = input("Ingrese el código del indicador: ").lower()
    
    if codigo not in APIService.INDICADORES:
        print("✗ Código de indicador inválido")
        pausar()
        return
    
    print(f"\n🌐 Consultando API para {codigo.upper()}...")
    
    try:
        resultado = APIService.obtener_indicador_actual(codigo)
        
        if resultado:
            print(f"\n✓ {resultado['nombre']}")
            print(f"  Código: {resultado['codigo']}")
            print(f"  Fecha: {resultado['fecha']}")
            print(f"  Valor: ${resultado['valor']:,.2f} {resultado.get('unidad_medida', 'Pesos')}")
            
            guardar = input("\n¿Desea guardar esta consulta en la BD? (s/n): ")
            if guardar.lower() == 's':
                nuevo_id = IndicadorDAO.create_with_sequence()
                fecha_valor = datetime.strptime(resultado['fecha'], '%Y-%m-%d').date()
                
                consulta = ConsultaIndicador(
                    nuevo_id,
                    resultado['nombre'],
                    resultado['codigo'],
                    fecha_valor,
                    resultado['valor'],
                    date.today(),
                    usuario_actual.id_usuario,
                    'https://mindicador.cl'
                )
                
                if IndicadorDAO.create(consulta):
                    print("✓ Consulta guardada en la base de datos")
        else:
            print("✗ No se pudo obtener el indicador")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    pausar()

def consultar_indicador_fecha():
    """Consulta el valor de un indicador en una fecha específica"""
    limpiar_pantalla()
    print("=== CONSULTAR INDICADOR POR FECHA ===\n")
    
    mostrar_indicadores_disponibles()
    
    codigo = input("Ingrese el código del indicador: ").lower()
    
    if codigo not in APIService.INDICADORES:
        print("✗ Código de indicador inválido")
        pausar()
        return
    
    fecha_str = input("Ingrese la fecha (dd-mm-yyyy): ")
    
    try:
        datetime.strptime(fecha_str, '%d-%m-%Y')
    except ValueError:
        print("✗ Formato de fecha inválido")
        pausar()
        return
    
    print(f"\n🌐 Consultando API para {codigo.upper()} en {fecha_str}...")
    
    try:
        resultado = APIService.obtener_indicador_fecha(codigo, fecha_str)
        
        if resultado:
            print(f"\n✓ {resultado['nombre']}")
            print(f"  Código: {resultado['codigo']}")
            print(f"  Fecha: {resultado['fecha']}")
            print(f"  Valor: ${resultado['valor']:,.2f}")
            
            guardar = input("\n¿Desea guardar esta consulta en la BD? (s/n): ")
            if guardar.lower() == 's':
                nuevo_id = IndicadorDAO.create_with_sequence()
                fecha_valor = datetime.strptime(resultado['fecha'], '%Y-%m-%d').date()
                
                consulta = ConsultaIndicador(
                    nuevo_id,
                    resultado['nombre'],
                    resultado['codigo'],
                    fecha_valor,
                    resultado['valor'],
                    date.today(),
                    usuario_actual.id_usuario,
                    'https://mindicador.cl'
                )
                
                IndicadorDAO.create(consulta)
        else:
            print("✗ No se encontró el indicador para esa fecha")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    pausar()

def consultar_periodo():
    """Consulta valores de un indicador en un periodo"""
    limpiar_pantalla()
    print("=== CONSULTAR PERIODO ===\n")
    
    mostrar_indicadores_disponibles()
    
    codigo = input("Ingrese el código del indicador: ").lower()
    
    if codigo not in APIService.INDICADORES:
        print("✗ Código de indicador inválido")
        pausar()
        return
    
    fecha_inicio = input("Fecha inicio (dd-mm-yyyy): ")
    fecha_fin = input("Fecha fin (dd-mm-yyyy): ")
    
    try:
        datetime.strptime(fecha_inicio, '%d-%m-%Y')
        datetime.strptime(fecha_fin, '%d-%m-%Y')
    except ValueError:
        print("✗ Formato de fecha inválido")
        pausar()
        return
    
    print(f"\n🌐 Consultando API para {codigo.upper()} en periodo {fecha_inicio} - {fecha_fin}...")
    
    try:
        resultados = APIService.obtener_periodo(codigo, fecha_inicio, fecha_fin)
        
        if resultados:
            print(f"\n✓ Se encontraron {len(resultados)} registros:\n")
            for r in resultados:
                print(f"  {r['fecha']}: ${r['valor']:,.2f}")
            
            print(f"\n  Total de registros: {len(resultados)}")
            
            guardar = input("\n¿Desea guardar todos estos registros en la BD? (s/n): ")
            if guardar.lower() == 's':
                guardados = 0
                for r in resultados:
                    nuevo_id = IndicadorDAO.create_with_sequence()
                    fecha_valor = datetime.strptime(r['fecha'], '%Y-%m-%d').date()
                    
                    consulta = ConsultaIndicador(
                        nuevo_id,
                        r['nombre'],
                        r['codigo'],
                        fecha_valor,
                        r['valor'],
                        date.today(),
                        usuario_actual.id_usuario,
                        'https://mindicador.cl'
                    )
                    
                    if IndicadorDAO.create(consulta):
                        guardados += 1
                
                print(f"✓ Se guardaron {guardados} registros en la base de datos")
        else:
            print("✗ No se encontraron registros en ese periodo")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    pausar()

def ver_mis_consultas():
    """Ver consultas registradas por el usuario actual"""
    limpiar_pantalla()
    print("=== MIS CONSULTAS REGISTRADAS ===\n")
    
    try:
        consultas = IndicadorDAO.read_by_usuario(usuario_actual.id_usuario)
        
        if consultas:
            print(f"✓ Tienes {len(consultas)} consulta(s) registrada(s):\n")
            for c in consultas:
                print(f"  {c}")
                print(f"    Consultado el: {c.fecha_consulta}")
                print()
        else:
            print("No tienes consultas registradas aún")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    pausar()

def ver_todas_consultas():
    """Ver todas las consultas del sistema"""
    limpiar_pantalla()
    print("=== TODAS LAS CONSULTAS DEL SISTEMA ===\n")
    
    try:
        consultas = IndicadorDAO.read_all(limit=50)
        
        if consultas:
            print(f"✓ Últimas {len(consultas)} consultas:\n")
            for c in consultas:
                print(f"  {c}")
                print(f"    Usuario ID: {c.id_usuario}, Fecha consulta: {c.fecha_consulta}")
                print()
        else:
            print("No hay consultas registradas")
            
    except Exception as e:
        print(f"✗ Error: {e}")
    
    pausar()

def menu_indicadores():
    """Menú para consultar indicadores económicos"""
    while True:
        limpiar_pantalla()
        print("""
        ========================================
        |    INDICADORES ECONÓMICOS - API      |
        |--------------------------------------|
        | 1. Consultar indicador actual        |
        | 2. Consultar indicador por fecha     |
        | 3. Consultar periodo                 |
        | 4. Ver mis consultas registradas     |
        | 5. Ver todas las consultas           |
        | 0. Volver al menú principal          |
        ========================================
        """)
        
        opcion = input("Elige una opción [1-5, 0]: ")
        
        if opcion == "1":
            consultar_indicador_actual()
        elif opcion == "2":
            consultar_indicador_fecha()
        elif opcion == "3":
            consultar_periodo()
        elif opcion == "4":
            ver_mis_consultas()
        elif opcion == "5":
            ver_todas_consultas()
        elif opcion == "0":
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()

# ============================================
# MENÚ CRUD: CLIENTES (ES2)
# ============================================

def menu_clientes():
    """Menú CRUD para gestión de clientes"""
    while True:
        limpiar_pantalla()
        print("""
        ====================================
        |       GESTIÓN: CLIENTES          |
        |----------------------------------|
        | 1. Crear cliente                 |
        | 2. Listar todos los clientes     |
        | 3. Buscar cliente por ID         |
        | 4. Actualizar cliente            |
        | 5. Eliminar cliente              |
        | 0. Volver al menú principal      |
        ====================================
        """)
        
        opcion = input("Elige una opción [1-5, 0]: ")
        
        if opcion == "1":
            limpiar_pantalla()
            print("=== CREAR CLIENTE ===\n")
            try:
                nuevo_id = ClienteDAO.create_with_sequence()
                rut = input("RUT (ej: 12345678-9): ")
                nombres = input("Nombres: ")
                apellidos = input("Apellidos: ")
                telefono = input("Teléfono: ")
                email = input("Email: ")
                direccion = input("Dirección: ")
                
                cliente = Cliente(nuevo_id, rut, nombres, apellidos, telefono, email, direccion)
                ClienteDAO.create(cliente)
            except ValueError as e:
                print(f"✗ Error de validación: {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "2":
            limpiar_pantalla()
            print("=== LISTADO DE CLIENTES ===\n")
            try:
                clientes = ClienteDAO.read_all()
                if clientes:
                    for cli in clientes:
                        print(f"  {cli}")
                else:
                    print("No hay clientes registrados.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "3":
            limpiar_pantalla()
            print("=== BUSCAR CLIENTE ===\n")
            try:
                id_cli = int(input("ID del cliente: "))
                cli = ClienteDAO.read_by_id(id_cli)
                if cli:
                    print(f"\n{cli}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "4":
            limpiar_pantalla()
            print("=== ACTUALIZAR CLIENTE ===\n")
            try:
                id_cli = int(input("ID del cliente a actualizar: "))
                cli = ClienteDAO.read_by_id(id_cli)
                
                if cli:
                    print(f"\nDatos actuales: {cli}\n")
                    print("Ingrese los nuevos datos (Enter para mantener):")
                    
                    rut = input(f"RUT [{cli.rut}]: ") or cli.rut
                    nombres = input(f"Nombres [{cli.nombres}]: ") or cli.nombres
                    apellidos = input(f"Apellidos [{cli.apellidos}]: ") or cli.apellidos
                    telefono = input(f"Teléfono [{cli.telefono}]: ") or cli.telefono
                    email = input(f"Email [{cli.email}]: ") or cli.email
                    direccion = input(f"Dirección [{cli.direccion}]: ") or cli.direccion
                    
                    cli.rut = rut
                    cli.nombres = nombres
                    cli.apellidos = apellidos
                    cli.telefono = telefono
                    cli.email = email
                    cli.direccion = direccion
                    
                    ClienteDAO.update(cli)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "5":
            limpiar_pantalla()
            print("=== ELIMINAR CLIENTE ===\n")
            try:
                id_cli = int(input("ID del cliente a eliminar: "))
                confirmacion = input("¿Está seguro? (s/n): ")
                if confirmacion.lower() == "s":
                    ClienteDAO.delete(id_cli)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "0":
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()


# ============================================
# MENÚ CRUD: MASCOTAS (ES2)
# ============================================

def menu_mascotas():
    """Menú CRUD para gestión de mascotas"""
    while True:
        limpiar_pantalla()
        print("""
        ====================================
        |       GESTIÓN: MASCOTAS          |
        |----------------------------------|
        | 1. Crear mascota                 |
        | 2. Listar todas las mascotas     |
        | 3. Buscar mascota por ID         |
        | 4. Actualizar mascota            |
        | 5. Eliminar mascota              |
        | 6. Listar mascotas por cliente   |
        | 0. Volver al menú principal      |
        ====================================
        """)
        
        opcion = input("Elige una opción [1-6, 0]: ")
        
        if opcion == "1":
            limpiar_pantalla()
            print("=== CREAR MASCOTA ===\n")
            try:
                nuevo_id = MascotaDAO.create_with_sequence()
                nombre = input("Nombre: ")
                print("Especies: PERRO, GATO, AVE, CONEJO, HAMSTER")
                especie = input("Especie: ").upper()
                raza = input("Raza: ")
                edad = int(input("Edad (años): "))
                color = input("Color: ")
                peso = float(input("Peso (kg): "))
                id_cliente = int(input("ID del dueño (cliente): "))
                
                mascota = Mascota(nuevo_id, nombre, especie, raza, edad, color, peso, id_cliente)
                MascotaDAO.create(mascota)
            except ValueError as e:
                print(f"✗ Error de validación: {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "2":
            limpiar_pantalla()
            print("=== LISTADO DE MASCOTAS ===\n")
            try:
                mascotas = MascotaDAO.read_all()
                if mascotas:
                    for masc in mascotas:
                        print(f"  {masc}")
                        if masc.es_cachorro():
                            print("    → Es cachorro")
                        if masc.es_senior():
                            print("    → Es senior")
                else:
                    print("No hay mascotas registradas.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "3":
            limpiar_pantalla()
            print("=== BUSCAR MASCOTA ===\n")
            try:
                id_masc = int(input("ID de la mascota: "))
                masc = MascotaDAO.read_by_id(id_masc)
                if masc:
                    print(f"\n{masc}")
                    print(f"Cachorro: {'Sí' if masc.es_cachorro() else 'No'}")
                    print(f"Senior: {'Sí' if masc.es_senior() else 'No'}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "4":
            limpiar_pantalla()
            print("=== ACTUALIZAR MASCOTA ===\n")
            try:
                id_masc = int(input("ID de la mascota a actualizar: "))
                masc = MascotaDAO.read_by_id(id_masc)
                
                if masc:
                    print(f"\nDatos actuales: {masc}\n")
                    print("Ingrese los nuevos datos (Enter para mantener):")
                    
                    nombre = input(f"Nombre [{masc.nombre}]: ") or masc.nombre
                    edad_str = input(f"Edad [{masc.edad}]: ")
                    edad = int(edad_str) if edad_str else masc.edad
                    peso_str = input(f"Peso [{masc.peso}]: ")
                    peso = float(peso_str) if peso_str else masc.peso
                    
                    masc.nombre = nombre
                    masc.edad = edad
                    masc.peso = peso
                    
                    MascotaDAO.update(masc)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "5":
            limpiar_pantalla()
            print("=== ELIMINAR MASCOTA ===\n")
            try:
                id_masc = int(input("ID de la mascota a eliminar: "))
                confirmacion = input("¿Está seguro? (s/n): ")
                if confirmacion.lower() == "s":
                    MascotaDAO.delete(id_masc)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "6":
            limpiar_pantalla()
            print("=== MASCOTAS POR CLIENTE ===\n")
            try:
                id_cli = int(input("ID del cliente: "))
                mascotas = MascotaDAO.read_by_cliente(id_cli)
                if mascotas:
                    print(f"\nMascotas del cliente {id_cli}:")
                    for masc in mascotas:
                        print(f"  {masc}")
                else:
                    print("El cliente no tiene mascotas registradas.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "0":
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()


# ============================================
# MENÚ CRUD: VETERINARIOS (ES2)
# ============================================

def menu_veterinarios():
    """Menú CRUD para gestión de veterinarios"""
    while True:
        limpiar_pantalla()
        print("""
        ====================================
        |     GESTIÓN: VETERINARIOS        |
        |----------------------------------|
        | 1. Crear veterinario             |
        | 2. Listar todos los veterinarios |
        | 3. Buscar veterinario por ID     |
        | 4. Actualizar veterinario        |
        | 5. Eliminar veterinario          |
        | 0. Volver al menú principal      |
        ====================================
        """)
        
        opcion = input("Elige una opción [1-5, 0]: ")
        
        if opcion == "1":
            limpiar_pantalla()
            print("=== CREAR VETERINARIO ===\n")
            try:
                nuevo_id = VeterinarioDAO.create_with_sequence()
                nombre = input("Nombre: ")
                apellido = input("Apellido: ")
                especialidad = input("Especialidad: ")
                telefono = input("Teléfono: ")
                email = input("Email: ")
                
                vet = Veterinario(nuevo_id, nombre, apellido, especialidad, telefono, email)
                VeterinarioDAO.create(vet)
            except ValueError as e:
                print(f"✗ Error de validación: {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "2":
            limpiar_pantalla()
            print("=== LISTADO DE VETERINARIOS ===\n")
            try:
                vets = VeterinarioDAO.read_all()
                if vets:
                    for vet in vets:
                        print(f"  {vet}")
                else:
                    print("No hay veterinarios registrados.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "3":
            limpiar_pantalla()
            print("=== BUSCAR VETERINARIO ===\n")
            try:
                id_vet = int(input("ID del veterinario: "))
                vet = VeterinarioDAO.read_by_id(id_vet)
                if vet:
                    print(f"\n{vet}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "4":
            limpiar_pantalla()
            print("=== ACTUALIZAR VETERINARIO ===\n")
            try:
                id_vet = int(input("ID del veterinario a actualizar: "))
                vet = VeterinarioDAO.read_by_id(id_vet)
                
                if vet:
                    print(f"\nDatos actuales: {vet}\n")
                    print("Ingrese los nuevos datos (Enter para mantener):")
                    
                    nombre = input(f"Nombre [{vet.nombre}]: ") or vet.nombre
                    apellido = input(f"Apellido [{vet.apellido}]: ") or vet.apellido
                    especialidad = input(f"Especialidad [{vet.especialidad}]: ") or vet.especialidad
                    telefono = input(f"Teléfono [{vet.telefono}]: ") or vet.telefono
                    email = input(f"Email [{vet.email}]: ") or vet.email
                    
                    vet.nombre = nombre
                    vet.apellido = apellido
                    vet.especialidad = especialidad
                    vet.telefono = telefono
                    vet.email = email
                    
                    VeterinarioDAO.update(vet)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "5":
            limpiar_pantalla()
            print("=== ELIMINAR VETERINARIO ===\n")
            try:
                id_vet = int(input("ID del veterinario a eliminar: "))
                confirmacion = input("¿Está seguro? (s/n): ")
                if confirmacion.lower() == "s":
                    VeterinarioDAO.delete(id_vet)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "0":
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()


# ============================================
# MENÚ CRUD: CITAS (ES2)
# ============================================

def menu_citas():
    """Menú CRUD para gestión de citas"""
    while True:
        limpiar_pantalla()
        print("""
        ====================================
        |         GESTIÓN: CITAS           |
        |----------------------------------|
        | 1. Crear cita                    |
        | 2. Listar todas las citas        |
        | 3. Buscar cita por ID            |
        | 4. Citas por mascota             |
        | 5. Citas por veterinario         |
        | 6. Actualizar cita               |
        | 7. Eliminar cita                 |
        | 0. Volver al menú principal      |
        ====================================
        """)
        
        opcion = input("Elige una opción [1-7, 0]: ")
        
        if opcion == "1":
            limpiar_pantalla()
            print("=== CREAR CITA ===\n")
            try:
                nuevo_id = CitaDAO.create_with_sequence()
                id_mascota = int(input("ID de la mascota: "))
                id_vet = int(input("ID del veterinario: "))
                fecha_str = input("Fecha (YYYY-MM-DD) [hoy]: ") or datetime.now().strftime("%Y-%m-%d")
                fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
                hora = input("Hora (ej: 10:00): ")
                motivo = input("Motivo de la consulta: ")
                print("\nEstados: PENDIENTE, CONFIRMADA, COMPLETADA, CANCELADA")
                estado = input("Estado [PENDIENTE]: ") or "PENDIENTE"
                
                cita = Cita(nuevo_id, id_mascota, id_vet, fecha, hora, motivo, estado)
                CitaDAO.create(cita)
            except ValueError as e:
                print(f"✗ Error de validación: {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "2":
            limpiar_pantalla()
            print("=== LISTADO DE CITAS ===\n")
            try:
                citas = CitaDAO.read_all()
                if citas:
                    for cita in citas:
                        print(f"  {cita}")
                        if cita.motivo:
                            print(f"    Motivo: {cita.motivo[:50]}...")
                else:
                    print("No hay citas registradas.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "3":
            limpiar_pantalla()
            print("=== BUSCAR CITA ===\n")
            try:
                id_cita = int(input("ID de la cita: "))
                cita = CitaDAO.read_by_id(id_cita)
                if cita:
                    print(f"\n{cita}")
                    print(f"Motivo: {cita.motivo}")
                    if cita.diagnostico:
                        print(f"Diagnóstico: {cita.diagnostico}")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "4":
            limpiar_pantalla()
            print("=== CITAS POR MASCOTA ===\n")
            try:
                id_masc = int(input("ID de la mascota: "))
                citas = CitaDAO.read_by_mascota(id_masc)
                if citas:
                    print(f"\nCitas de la mascota {id_masc}:")
                    for cita in citas:
                        print(f"  {cita}")
                    print(f"\nTotal de citas: {len(citas)}")
                else:
                    print("La mascota no tiene citas registradas.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "5":
            limpiar_pantalla()
            print("=== CITAS POR VETERINARIO ===\n")
            try:
                id_vet = int(input("ID del veterinario: "))
                citas = CitaDAO.read_by_veterinario(id_vet)
                if citas:
                    print(f"\nCitas del veterinario {id_vet}:")
                    for cita in citas:
                        print(f"  {cita}")
                    print(f"\nTotal de citas: {len(citas)}")
                else:
                    print("El veterinario no tiene citas asignadas.")
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "6":
            limpiar_pantalla()
            print("=== ACTUALIZAR CITA ===\n")
            try:
                id_cita = int(input("ID de la cita a actualizar: "))
                cita = CitaDAO.read_by_id(id_cita)
                
                if cita:
                    print(f"\nDatos actuales: {cita}\n")
                    print("Ingrese los nuevos datos (Enter para mantener):")
                    
                    estado = input(f"Estado [{cita.estado}]: ") or cita.estado
                    diagnostico = input(f"Diagnóstico: ")
                    
                    cita.estado = estado
                    if diagnostico:
                        cita.diagnostico = diagnostico
                    
                    CitaDAO.update(cita)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "7":
            limpiar_pantalla()
            print("=== ELIMINAR CITA ===\n")
            try:
                id_cita = int(input("ID de la cita a eliminar: "))
                confirmacion = input("¿Está seguro? (s/n): ")
                if confirmacion.lower() == "s":
                    CitaDAO.delete(id_cita)
            except Exception as e:
                print(f"✗ Error: {e}")
            pausar()
        
        elif opcion == "0":
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()


# ============================================
# MENÚ PRINCIPAL CON LOGIN
# ============================================

def main():
    """Función principal del sistema con autenticación"""
    global usuario_actual
    
    limpiar_pantalla()
    print("=" * 50)
    print("SISTEMA DE GESTIÓN VETERINARIA - ES3")
    print("Mauricio Bustamante - INACAP")
    print("=" * 50)
    print("\nProbando conexión a la base de datos...")
    
    if not test_connection():
        print("\n✗ No se pudo conectar a la base de datos.")
        print("Verifique la configuración en el archivo .env")
        pausar()
        return
    
    # Sistema de login
    if not mostrar_login():
        return
    
    # Menú principal después del login
    while True:
        limpiar_pantalla()
        print(f"\n👤 Usuario: {usuario_actual.nombre} ({usuario_actual.rol})")
        print("""
        ====================================
        |  SISTEMA GESTIÓN VETERINARIA     |
        |----------------------------------|
        | 1. Gestionar Clientes            |
        | 2. Gestionar Mascotas            |
        | 3. Gestionar Veterinarios        |
        | 4. Gestionar Citas               |
        | 5. Indicadores Económicos        |
        | 0. Cerrar Sesión                 |
        ====================================
        """)
        
        opcion = input("Elige una opción [1-5, 0]: ")
        
        if opcion == "1":
            menu_clientes()
        elif opcion == "2":
            menu_mascotas()
        elif opcion == "3":
            menu_veterinarios()
        elif opcion == "4":
            menu_citas()
        elif opcion == "5":
            menu_indicadores()
        elif opcion == "0":
            limpiar_pantalla()
            print(f"\n¡Hasta luego {usuario_actual.nombre}!")
            print("Sesión cerrada correctamente.\n")
            usuario_actual = None
            break
        else:
            print("✗ Opción incorrecta.")
            pausar()

if __name__ == "__main__":
    main()