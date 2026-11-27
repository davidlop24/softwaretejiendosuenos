import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

NOMBRE_NEGOCIO = "Tejiendo Sueños"
CARPETA_DATOS = Path("datos")
ARCHIVO_PEDIDOS = CARPETA_DATOS / "pedidos.csv"
ARCHIVO_CLIENTES = CARPETA_DATOS / "clientes.csv"
ARCHIVO_GASTOS = CARPETA_DATOS / "gastos.csv"

ESTADOS_PEDIDO = ["Pendiente", "En elaboración", "Terminado", "Entregado", "Cancelado"]
TAMANOS_PELUCHE = ["Pequeño", "Mediano", "Grande", "Personalizado"]

COLUMNAS_PEDIDOS = [
    "ID", "Cliente", "Contacto", "Producto", "Tamaño", "Cantidad",
    "Detalles", "Costo materiales", "Mano de obra", "Otros costos",
    "Costo total", "Precio venta", "Ganancia estimada", "Anticipo",
    "Saldo", "Fecha pedido", "Fecha entrega", "Estado"
]

COLUMNAS_CLIENTES = ["Nombre", "Contacto"]

COLUMNAS_GASTOS = [
    "ID", "Concepto", "Categoria", "Monto", "Fecha"
]


def CrearArchivos():
    CARPETA_DATOS.mkdir(exist_ok=True)

    archivos = [
        (ARCHIVO_PEDIDOS, COLUMNAS_PEDIDOS),
        (ARCHIVO_CLIENTES, COLUMNAS_CLIENTES),
        (ARCHIVO_GASTOS, COLUMNAS_GASTOS)
    ]

    for archivo, columnas in archivos:
        if not archivo.exists():
            pd.DataFrame(columns=columnas).to_csv(
                archivo,
                index=False,
                encoding="utf-8-sig"
            )


def CargarDatos(archivo):
    try:
        return pd.read_csv(archivo, encoding="utf-8-sig")
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame()


def GuardarDatos(datos, archivo):
    datos.to_csv(
        archivo,
        index=False,
        encoding="utf-8-sig"
    )


def CargarPedidos():
    return CargarDatos(ARCHIVO_PEDIDOS)


def CargarClientes():
    return CargarDatos(ARCHIVO_CLIENTES)


def CargarGastos():
    return CargarDatos(ARCHIVO_GASTOS)


def RegistrarCliente(nombre, contacto):
    clientes = CargarClientes()

    if nombre.strip() == "":
        return

    existeCliente = False

    if not clientes.empty:
        existeCliente = clientes["Nombre"].astype(str).str.lower().eq(
            nombre.strip().lower()
        ).any()

    if not existeCliente:
        nuevoCliente = pd.DataFrame([{
            "Nombre": nombre.strip(),
            "Contacto": contacto.strip()
        }])

        clientes = pd.concat(
            [clientes, nuevoCliente],
            ignore_index=True
        )

        GuardarDatos(clientes, ARCHIVO_CLIENTES)


def MostrarInicio():
    pedidos = CargarPedidos()
    clientes = CargarClientes()
    gastos = CargarGastos()

    st.title("Panel principal")
    st.write("Bienvenido al sistema de gestión de Tejiendo Sueños.")

    totalPedidos = len(pedidos)
    totalClientes = len(clientes)

    ventasTotales = 0
    costosTotales = 0
    gastosTotales = 0
    pedidosPendientes = 0

    if not pedidos.empty:
        pedidosActivos = pedidos[pedidos["Estado"] != "Cancelado"]

        ventasTotales = pd.to_numeric(
            pedidosActivos["Precio venta"],
            errors="coerce"
        ).fillna(0).sum()

        costosTotales = pd.to_numeric(
            pedidosActivos["Costo total"],
            errors="coerce"
        ).fillna(0).sum()

        pedidosPendientes = len(
            pedidos[pedidos["Estado"].isin(
                ["Pendiente", "En elaboración"]
            )]
        )

    if not gastos.empty:
        gastosTotales = pd.to_numeric(
            gastos["Monto"],
            errors="coerce"
        ).fillna(0).sum()

    gananciaEstimada = ventasTotales - costosTotales - gastosTotales

    columna1, columna2, columna3 = st.columns(3)
    columna1.metric("Pedidos registrados", totalPedidos)
    columna2.metric("Clientes registrados", totalClientes)
    columna3.metric("Pedidos pendientes", pedidosPendientes)

    columna4, columna5, columna6 = st.columns(3)
    columna4.metric("Ventas registradas", f"Bs {ventasTotales:.2f}")
    columna5.metric("Gastos registrados", f"Bs {gastosTotales:.2f}")
    columna6.metric("Resultado estimado", f"Bs {gananciaEstimada:.2f}")

    st.subheader("Últimos pedidos")

    if pedidos.empty:
        st.info("Todavía no hay pedidos registrados.")
    else:
        st.dataframe(
            pedidos.tail(5).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )


def RegistrarPedido():
    st.title("Registrar pedido")
    st.write("Introduce los datos del nuevo pedido personalizado.")

    with st.form("formulario_pedido"):
        nombreCliente = st.text_input("Nombre del cliente")
        contacto = st.text_input("Teléfono o contacto")
        producto = st.text_input("Nombre del peluche o personaje")

        tamano = st.selectbox(
            "Tamaño del peluche",
            TAMANOS_PELUCHE
        )

        cantidad = st.number_input(
            "Cantidad",
            min_value=1,
            step=1
        )

        detalles = st.text_area("Detalles y características del pedido")

        st.subheader("Costos del pedido")

        costoMateriales = st.number_input(
            "Costo de materiales (Bs)",
            min_value=0.0,
            step=1.0
        )

        manoObra = st.number_input(
            "Costo de mano de obra (Bs)",
            min_value=0.0,
            step=1.0
        )

        otrosCostos = st.number_input(
            "Otros costos (Bs)",
            min_value=0.0,
            step=1.0
        )

        precioVenta = st.number_input(
            "Precio de venta total (Bs)",
            min_value=0.0,
            step=1.0
        )

        anticipo = st.number_input(
            "Anticipo recibido (Bs)",
            min_value=0.0,
            step=1.0
        )

        fechaEntrega = st.date_input(
            "Fecha de entrega",
            value=date.today()
        )

        enviarPedido = st.form_submit_button("Guardar pedido")

    if enviarPedido:
        if not nombreCliente.strip() or not producto.strip():
            st.error("Debes ingresar el nombre del cliente y del producto.")
            return

        if anticipo > precioVenta:
            st.error("El anticipo no puede superar el precio de venta.")
            return

        costoTotal = (
            costoMateriales + manoObra + otrosCostos
        ) * cantidad

        precioTotal = precioVenta * cantidad
        anticipoTotal = anticipo
        saldo = precioTotal - anticipoTotal
        ganancia = precioTotal - costoTotal

        pedidos = CargarPedidos()

        nuevoId = 1

        if not pedidos.empty:
            nuevoId = pd.to_numeric(
                pedidos["ID"],
                errors="coerce"
            ).fillna(0).max() + 1

        nuevoPedido = pd.DataFrame([{
            "ID": int(nuevoId),
            "Cliente": nombreCliente.strip(),
            "Contacto": contacto.strip(),
            "Producto": producto.strip(),
            "Tamaño": tamano,
            "Cantidad": int(cantidad),
            "Detalles": detalles.strip(),
            "Costo materiales": costoMateriales * cantidad,
            "Mano de obra": manoObra * cantidad,
            "Otros costos": otrosCostos * cantidad,
            "Costo total": costoTotal,
            "Precio venta": precioTotal,
            "Ganancia estimada": ganancia,
            "Anticipo": anticipoTotal,
            "Saldo": saldo,
            "Fecha pedido": str(date.today()),
            "Fecha entrega": str(fechaEntrega),
            "Estado": "Pendiente"
        }])

        pedidos = pd.concat(
            [pedidos, nuevoPedido],
            ignore_index=True
        )

        GuardarDatos(pedidos, ARCHIVO_PEDIDOS)
        RegistrarCliente(nombreCliente, contacto)

        st.success("El pedido se registró correctamente.")

        st.write(f"Costo total: Bs {costoTotal:.2f}")
        st.write(f"Precio de venta: Bs {precioTotal:.2f}")
        st.write(f"Ganancia estimada: Bs {ganancia:.2f}")
        st.write(f"Saldo pendiente: Bs {saldo:.2f}")


def GestionarPedidos():
    st.title("Gestionar pedidos")

    pedidos = CargarPedidos()

    if pedidos.empty:
        st.info("No existen pedidos registrados.")
        return

    st.dataframe(
        pedidos,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Actualizar pedido")

    pedidoId = st.selectbox(
        "Selecciona el ID del pedido",
        pedidos["ID"].tolist()
    )

    pedidoSeleccionado = pedidos[
        pedidos["ID"] == pedidoId
    ].iloc[0]

    nuevoEstado = st.selectbox(
        "Estado del pedido",
        ESTADOS_PEDIDO,
        index=ESTADOS_PEDIDO.index(pedidoSeleccionado["Estado"])
        if pedidoSeleccionado["Estado"] in ESTADOS_PEDIDO else 0
    )

    nuevoAnticipo = st.number_input(
        "Anticipo recibido (Bs)",
        min_value=0.0,
        value=float(pedidoSeleccionado["Anticipo"]),
        step=1.0
    )

    if st.button("Actualizar pedido"):
        precioVenta = float(pedidoSeleccionado["Precio venta"])

        if nuevoAnticipo > precioVenta:
            st.error("El anticipo no puede superar el precio de venta.")
            return

        pedidos.loc[
            pedidos["ID"] == pedidoId,
            "Estado"
        ] = nuevoEstado

        pedidos.loc[
            pedidos["ID"] == pedidoId,
            "Anticipo"
        ] = nuevoAnticipo

        pedidos.loc[
            pedidos["ID"] == pedidoId,
            "Saldo"
        ] = precioVenta - nuevoAnticipo

        GuardarDatos(pedidos, ARCHIVO_PEDIDOS)

        st.success("El pedido se actualizó correctamente.")
        st.rerun()


def MostrarClientes():
    st.title("Clientes")

    clientes = CargarClientes()

    st.subheader("Registrar nuevo cliente")

    with st.form("formulario_cliente"):
        nombreCliente = st.text_input("Nombre completo")
        contacto = st.text_input("Teléfono o contacto")
        guardarCliente = st.form_submit_button("Registrar cliente")

    if guardarCliente:
        if not nombreCliente.strip():
            st.error("Debes ingresar el nombre del cliente.")
        else:
            RegistrarCliente(nombreCliente, contacto)
            st.success("Cliente registrado correctamente.")
            st.rerun()

    st.subheader("Lista de clientes")

    clientes = CargarClientes()

    if clientes.empty:
        st.info("Todavía no hay clientes registrados.")
    else:
        st.dataframe(
            clientes,
            use_container_width=True,
            hide_index=True
        )


def RegistrarGasto():
    st.title("Registrar gasto")

    with st.form("formulario_gasto"):
        concepto = st.text_input("Concepto del gasto")

        categoria = st.selectbox(
            "Categoría",
            [
                "Materiales",
                "Herramientas",
                "Publicidad",
                "Transporte",
                "Servicios",
                "Otros"
            ]
        )

        monto = st.number_input(
            "Monto (Bs)",
            min_value=0.0,
            step=1.0
        )

        fechaGasto = st.date_input(
            "Fecha del gasto",
            value=date.today()
        )

        guardarGasto = st.form_submit_button("Guardar gasto")

    if guardarGasto:
        if not concepto.strip():
            st.error("Debes ingresar el concepto del gasto.")
            return

        gastos = CargarGastos()

        nuevoId = 1

        if not gastos.empty:
            nuevoId = pd.to_numeric(
                gastos["ID"],
                errors="coerce"
            ).fillna(0).max() + 1

        nuevoGasto = pd.DataFrame([{
            "ID": int(nuevoId),
            "Concepto": concepto.strip(),
            "Categoria": categoria,
            "Monto": monto,
            "Fecha": str(fechaGasto)
        }])

        gastos = pd.concat(
            [gastos, nuevoGasto],
            ignore_index=True
        )

        GuardarDatos(gastos, ARCHIVO_GASTOS)

        st.success("Gasto registrado correctamente.")


def MostrarHistorialGastos():
    st.title("Historial de gastos")

    gastos = CargarGastos()

    if gastos.empty:
        st.info("Todavía no hay gastos registrados.")
        return

    gastos["Monto"] = pd.to_numeric(
        gastos["Monto"],
        errors="coerce"
    ).fillna(0)

    st.metric(
        "Total de gastos",
        f"Bs {gastos['Monto'].sum():.2f}"
    )

    st.dataframe(
        gastos,
        use_container_width=True,
        hide_index=True
    )


def MostrarReportes():
    st.title("Reportes del negocio")

    pedidos = CargarPedidos()
    gastos = CargarGastos()

    if pedidos.empty:
        st.info("No existen pedidos para generar reportes.")
        return

    pedidosActivos = pedidos[
        pedidos["Estado"] != "Cancelado"
    ].copy()

    columnasNumericas = [
        "Precio venta",
        "Costo total",
        "Ganancia estimada",
        "Saldo"
    ]

    for columna in columnasNumericas:
        pedidosActivos[columna] = pd.to_numeric(
            pedidosActivos[columna],
            errors="coerce"
        ).fillna(0)

    ventasTotales = pedidosActivos["Precio venta"].sum()
    costosTotales = pedidosActivos["Costo total"].sum()
    margenEstimado = pedidosActivos["Ganancia estimada"].sum()

    gastosTotales = 0

    if not gastos.empty:
        gastos["Monto"] = pd.to_numeric(
            gastos["Monto"],
            errors="coerce"
        ).fillna(0)

        gastosTotales = gastos["Monto"].sum()

    resultadoEstimado = margenEstimado - gastosTotales

    columna1, columna2 = st.columns(2)
    columna1.metric("Ventas", f"Bs {ventasTotales:.2f}")
    columna2.metric("Costos de pedidos", f"Bs {costosTotales:.2f}")

    columna3, columna4 = st.columns(2)
    columna3.metric("Margen de pedidos", f"Bs {margenEstimado:.2f}")
    columna4.metric("Gastos registrados", f"Bs {gastosTotales:.2f}")

    st.metric(
        "Resultado estimado después de gastos",
        f"Bs {resultadoEstimado:.2f}"
    )

    st.subheader("Ventas por producto")

    ventasPorProducto = pedidosActivos.groupby(
        "Producto"
    )["Precio venta"].sum()

    st.bar_chart(ventasPorProducto)

    st.subheader("Pedidos por estado")

    pedidosPorEstado = pedidos["Estado"].value_counts()

    st.bar_chart(pedidosPorEstado)

    st.subheader("Detalle de pedidos")

    st.dataframe(
        pedidosActivos,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Descargar reporte CSV",
        data=pedidosActivos.to_csv(index=False).encode("utf-8-sig"),
        file_name="reporte_pedidos.csv",
        mime="text/csv"
    )


def ConfigurarAplicacion():
    st.set_page_config(
        page_title=NOMBRE_NEGOCIO,
        page_icon="🧸",
        layout="wide"
    )

    CrearArchivos()


def EjecutarAplicacion():
    ConfigurarAplicacion()

    st.sidebar.title(NOMBRE_NEGOCIO)

    opcion = st.sidebar.radio(
        "Menú principal",
        [
            "Inicio",
            "Registrar pedido",
            "Gestionar pedidos",
            "Clientes",
            "Registrar gasto",
            "Historial de gastos",
            "Reportes"
        ]
    )

    if opcion == "Inicio":
        MostrarInicio()

    elif opcion == "Registrar pedido":
        RegistrarPedido()

    elif opcion == "Gestionar pedidos":
        GestionarPedidos()

    elif opcion == "Clientes":
        MostrarClientes()

    elif opcion == "Registrar gasto":
        RegistrarGasto()

    elif opcion == "Historial de gastos":
        MostrarHistorialGastos()

    elif opcion == "Reportes":
        MostrarReportes()


EjecutarAplicacion()