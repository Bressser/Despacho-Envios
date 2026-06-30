import wx
import random

class Operario:
    def __init__(self, nombre):
        self.id_operario = random.randint(1000, 9999) 
        self.nombre = nombre

    def __str__(self):
        return f"{self.nombre} (ID: {self.id_operario})"

class Envio:
    def __init__(self, codigo_seguimiento, destino):
        self.codigo_seguimiento = codigo_seguimiento
        self.destino = destino
        self.estado = "Pendiente"
        self.operario_asignado = None

    def asignar_operario(self, operario):
        self.operario_asignado = operario
        self.estado = "En Preparación"
        
    def despachar(self):
        self.estado = "Finalizado"

lista_envios = [Envio("ENV-001", "CABA"), Envio("ENV-002", "Córdoba")]

class DialogoNuevoEnvio(wx.Dialog):
    def __init__(self, parent, titulo):
        super().__init__(parent, title=titulo)
        
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)
        
        hbox1 = wx.BoxSizer(wx.HORIZONTAL)
        lbl_codigo = wx.StaticText(panel, label="Código:")
        self.txt_codigo = wx.TextCtrl(panel)
        hbox1.Add(lbl_codigo, flag=wx.RIGHT | wx.ALIGN_CENTER_VERTICAL, border=8)
        hbox1.Add(self.txt_codigo, proportion=1)
        vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
        
        hbox2 = wx.BoxSizer(wx.HORIZONTAL)
        lbl_destino = wx.StaticText(panel, label="Destino:")
        self.txt_destino = wx.TextCtrl(panel)
        hbox2.Add(lbl_destino, flag=wx.RIGHT | wx.ALIGN_CENTER_VERTICAL, border=8)
        hbox2.Add(self.txt_destino, proportion=1)
        vbox.Add(hbox2, flag=wx.EXPAND|wx.ALL, border=10)
        
        btn_box = wx.BoxSizer(wx.HORIZONTAL)
        btn_guardar = wx.Button(panel, label="Guardar Envío")
        btn_guardar.Bind(wx.EVT_BUTTON, self.on_guardar)
        btn_box.Add(btn_guardar)
        
        vbox.Add(btn_box, flag=wx.ALIGN_CENTER|wx.TOP|wx.BOTTOM, border=15)
        panel.SetSizer(vbox)
        
        dialog_sizer = wx.BoxSizer(wx.VERTICAL)
        dialog_sizer.Add(panel, 1, wx.EXPAND)
        self.SetSizer(dialog_sizer)
        
        self.Fit()
        self.Center()

    def on_guardar(self, event):
        codigo = self.txt_codigo.GetValue().strip()
        destino = self.txt_destino.GetValue().strip()
        
        if not codigo or not destino:
            wx.MessageBox("Debe completar todos los campos", "Error", wx.ICON_ERROR)
            return
            
        self.nuevo_envio = Envio(codigo, destino)
        self.EndModal(wx.ID_OK)

class DialogoAsignacion(wx.Dialog):
    def __init__(self, parent, titulo, envio):
        super().__init__(parent, title=titulo)
        self.envio = envio
        
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)
        
        lbl_info = wx.StaticText(panel, label=f"Asignar operario a: {envio.codigo_seguimiento}")
        vbox.Add(lbl_info, flag=wx.ALL, border=10)
        
        self.txt_operario = wx.TextCtrl(panel, size=(250, -1))
        self.txt_operario.SetHint("Nombre del operario...")
        vbox.Add(self.txt_operario, flag=wx.ALL|wx.EXPAND, border=10)
        
        btn_box = wx.BoxSizer(wx.HORIZONTAL)
        btn_aceptar = wx.Button(panel, label="Asignar Operario")
        btn_aceptar.Bind(wx.EVT_BUTTON, self.on_asignar)
        btn_box.Add(btn_aceptar)
        
        vbox.Add(btn_box, flag=wx.ALIGN_CENTER|wx.TOP|wx.BOTTOM, border=15)
        panel.SetSizer(vbox)

        dialog_sizer = wx.BoxSizer(wx.VERTICAL)
        dialog_sizer.Add(panel, 1, wx.EXPAND)
        self.SetSizer(dialog_sizer)
        self.Fit()
        self.Center()

    def on_asignar(self, event):
        nombre = self.txt_operario.GetValue().strip()
        
        if not nombre:
            wx.MessageBox("Debe ingresar un nombre", "Error", wx.ICON_ERROR)
            return
            
        if any(char.isdigit() for char in nombre):
            wx.MessageBox("El nombre del operario no puede contener números.", "Validación", wx.ICON_WARNING)
            return
            
        operario_nuevo = Operario(nombre)
        self.envio.asignar_operario(operario_nuevo)
        self.EndModal(wx.ID_OK)

class VentanaPrincipal(wx.Frame):
    def __init__(self):
        ancho_pantalla, alto_pantalla = wx.DisplaySize()
        
        ancho_dinamico = int(ancho_pantalla * 0.6)
        alto_dinamico = int(alto_pantalla * 0.5)

        super().__init__(parent=None, title='Gestor de Despachos', size=(ancho_dinamico, alto_dinamico))
        
        self.panel = wx.Panel(self)
        self.init_ui()
        self.cargar_datos()
        
        self.Center()

    def init_ui(self):
        vbox = wx.BoxSizer(wx.VERTICAL)

        self.lista = wx.ListCtrl(self.panel, style=wx.LC_REPORT | wx.BORDER_SUNKEN)
        self.lista.InsertColumn(0, 'Código', width=120)
        self.lista.InsertColumn(1, 'Destino', width=150)
        self.lista.InsertColumn(2, 'Estado', width=120)
        self.lista.InsertColumn(3, 'Operario', width=180)
        vbox.Add(self.lista, proportion=1, flag=wx.ALL|wx.EXPAND, border=10)

        hbox = wx.BoxSizer(wx.HORIZONTAL)
        
        btn_nuevo = wx.Button(self.panel, label='Nuevo Envío')
        btn_nuevo.Bind(wx.EVT_BUTTON, self.on_nuevo_envio)
        hbox.Add(btn_nuevo, flag=wx.RIGHT, border=10)

        btn_asignar = wx.Button(self.panel, label='Asignar Operario')
        btn_asignar.Bind(wx.EVT_BUTTON, self.on_abrir_asignacion)
        hbox.Add(btn_asignar, flag=wx.RIGHT, border=10)

        btn_finalizar = wx.Button(self.panel, label='Finalizar Envío')
        btn_finalizar.Bind(wx.EVT_BUTTON, self.on_finalizar_envio)
        hbox.Add(btn_finalizar, flag=wx.RIGHT, border=10)

        vbox.Add(hbox, flag=wx.ALIGN_CENTER|wx.BOTTOM, border=10)
        self.panel.SetSizer(vbox)

    def cargar_datos(self):
        self.lista.DeleteAllItems()
        for idx, envio in enumerate(lista_envios):
            self.lista.InsertItem(idx, envio.codigo_seguimiento)
            self.lista.SetItem(idx, 1, envio.destino)
            self.lista.SetItem(idx, 2, envio.estado)
            operario_nombre = envio.operario_asignado.nombre if envio.operario_asignado else "Sin asignar"
            self.lista.SetItem(idx, 3, operario_nombre)

    def on_nuevo_envio(self, event):
        dialogo = DialogoNuevoEnvio(self, "Agregar Nuevo Envío")
        if dialogo.ShowModal() == wx.ID_OK:
            lista_envios.append(dialogo.nuevo_envio)
            self.cargar_datos()
        dialogo.Destroy()

    def on_abrir_asignacion(self, event):
        seleccion = self.lista.GetFirstSelected()
        if seleccion == -1:
            wx.MessageBox("Seleccione un envío de la lista", "Aviso", wx.ICON_INFORMATION)
            return

        envio_seleccionado = lista_envios[seleccion]
        
        if envio_seleccionado.estado == "Finalizado":
            wx.MessageBox("Este envío ya fue finalizado y no se puede reasignar.", "Aviso", wx.ICON_INFORMATION)
            return
            
        dialogo = DialogoAsignacion(self, "Asignar Tarea", envio_seleccionado)
        if dialogo.ShowModal() == wx.ID_OK:
            self.cargar_datos() 
        dialogo.Destroy()

    def on_finalizar_envio(self, event):
        seleccion = self.lista.GetFirstSelected()
        if seleccion == -1:
            wx.MessageBox("Seleccione un envío de la lista para finalizar", "Aviso", wx.ICON_INFORMATION)
            return

        envio_seleccionado = lista_envios[seleccion]
        
        if envio_seleccionado.estado == "Pendiente":
            wx.MessageBox("Debe asignar un operario antes de poder finalizar el envío.", "Atención", wx.ICON_WARNING)
            return
            
        envio_seleccionado.despachar()
        self.cargar_datos()

if __name__ == '__main__':
    app = wx.App(False)
    frame = VentanaPrincipal()
    frame.Show()
    app.MainLoop()