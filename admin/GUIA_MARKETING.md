# Guía del blog para el equipo de mercadeo

## Entrar
1. Abra **https://gymconsultoresjuridicos.com/admin/**
2. Pulse **Sign In with GitHub** y entre con su cuenta de GitHub (con verificación en dos pasos).
3. Si no puede entrar, pida a Wilson que lo agregue como colaborador del repositorio.

## Crear un artículo
1. En el menú, elija la categoría: **Artículos – Comercial, Contratación Estatal, Tributario, Laboral, Público, Emprendimiento, Penal o Extinción de Dominio**. La categoría no se puede cambiar después.
2. Pulse **New** y llene el formulario. Cada campo muestra su regla debajo.
3. **Dirección (URL):** el panel la crea a partir del título. **Antes de guardar por primera vez**, acórtela a la palabra clave, por ejemplo `liquidacion-laboral`. Después de crear el artículo ya no se puede cambiar.
4. **Contenido:** empiece con un **Título 2**. Nunca use Título 1: el título del artículo ya es el H1. Use párrafos cortos, listas y tablas.
5. Deje **Borrador** activado y pulse **Save**. El artículo queda guardado, pero no aparece en el sitio.

## Publicar
Solo cuando el abogado autor haya revisado el texto:
1. Abra el artículo. Confirme que no quede ninguna marca **[VERIFICAR…]** ni **BORRADOR**, incluido el texto alternativo de la imagen: el sitio no publica un artículo que las tenga.
2. Ponga la fecha de hoy en **Fecha de publicación** y en **Fecha de actualización**.
3. Desactive **Borrador**.
4. Marque **Revisado por el abogado autor**.
5. Pulse **Save**.

El artículo aparece en el sitio en **2 a 5 minutos**: en el blog, en su categoría y en el módulo de su página de servicio.

## Corregir un artículo publicado
1. Ábralo y haga el cambio.
2. Cambie la **Fecha de actualización** si cambió el contenido (no por un error de tipeo).
3. Pulse **Save**.

Para retirar un artículo, active **Borrador** otra vez. **Delete** lo borra del todo.

## Si recibe un correo de GitHub ("Run failed")
Significa que el artículo **no se publicó** y el sitio quedó como estaba.
1. Abra el enlace del correo, entre al paso **Construir (revisa los artículos)** y lea las líneas que empiezan por un guion bajo el título **"EL SITIO NO SE ACTUALIZÓ"**. Cada línea dice el archivo y qué corregir. Por ejemplo: *"El título para Google tiene 64 caracteres (máximo 60)"*.
2. Corrija el artículo en `/admin/` y pulse **Save**. Se intenta publicar de nuevo.
3. Si no entiende el mensaje, reenvíe el correo a Wilson.

## Reglas que el sitio revisa solo
- Campos obligatorios llenos.
- Título hasta 70 caracteres, título para Google hasta 60 y descripción hasta 155.
- La imagen existe.
- La palabra clave no se repite con otro artículo ni con una página de servicio.
- No hay promesas de resultados ("garantizamos"), por la Ley 1123 de 2007.
- La casilla **Revisado por el abogado autor** está marcada.
- En los artículos redactados por Claude, **Revisado por** tiene el nombre de un abogado.
- No quedan marcas **[VERIFICAR…]** ni **BORRADOR** en el texto.

## Reglas que dependen de usted
Vea el detalle en "GyM_website_blogs.md" §9.
- **Imágenes:** use fotos propias o con licencia. Nunca documentos ni rostros de clientes.
- **Redacción:** escriba de "usted".
- **Datos legales:** cada cifra, plazo y norma debe estar verificada por el abogado.
- **Otros canales:** comparta cada artículo en LinkedIn, Instagram y el perfil de Google, con el enlace al artículo.

## Artículos escritos con Claude
**Todos los días** (7:13 a. m.), Claude escribe un artículo como versión final, con una portada de la marca, y lo guarda como **Borrador** en su categoría. Nunca lo publica.

**Qué escribe cada día:**
| Día | Especialidad | Fuente |
|---|---|---|
| Lunes | Laboral | Boletines de la Corte Suprema (Sala Laboral) y de la Corte Constitucional |
| Martes | Tributario | Boletín del Consejo de Estado (Sección Cuarta) |
| Miércoles | Comercial | Boletines de la Corte Suprema (Sala Civil) |
| Jueves | Contratación Estatal | Boletín del Consejo de Estado (Sección Tercera) |
| Viernes | Penal | Boletines de la Corte Suprema (Sala Penal) |
| Sábado | Público | Consejo de Estado y Corte Constitucional |
| Domingo | Guía práctica | El primer tema **Pendiente** del calendario |

De lunes a sábado Claude elige una decisión reciente e importante para las empresas y explica qué decidió la corte y qué cambia para el cliente. Extinción de dominio está en pausa.

**¿Vio una noticia en Ámbito Jurídico u otro medio?** Agregue un tema **Pendiente** en el calendario con la categoría de la especialidad y pegue el enlace de la noticia en **indicaciones para Claude**. Claude lo escribe el próximo día de esa especialidad, con base en la decisión o la norma oficial (Ámbito Jurídico no permite la lectura automática, por eso el enlace es solo la pista).

**Calendario de artículos (Claude)** (menú del panel):
- El orden de la lista es el orden en que Claude escribe las guías. Arrastre los temas para cambiarlo.
- **Agregar un tema:** título, categoría, palabra clave, dirección (URL), autor, servicio y, si quiere, indicaciones para Claude. Estado **Pendiente**.
- **Propuesto:** un tema que sugirió Claude porque quedaban pocos. Cámbielo a **Pendiente** para aprobarlo, o bórrelo.
- **Pausado:** Claude lo salta. **Borrador:** Claude ya lo escribió. **Publicado:** cámbielo usted cuando lo publique.

**Para publicar un borrador de Claude:**
1. Envíelo al abogado autor para que lo lea. En **Notas de Claude para el abogado** están los puntos que conviene confirmar primero (esas notas no salen en el sitio).
2. Si quiere, cambie la portada por una foto propia o con licencia.
3. Siga los pasos de **Publicar** de arriba y, además, elija en **Revisado por** el abogado que leyó el texto. Sin ese dato, el sitio no publica un artículo redactado por Claude.
4. En el calendario, cambie el estado del tema a **Publicado**.
