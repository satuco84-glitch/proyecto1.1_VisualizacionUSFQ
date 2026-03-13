var req;
function callPage(pageUrl, divElementId, loadinglMessage, pageErrorMessage) {
     document.getElementById(divElementId).innerHTML = loadinglMessage;
     try {
     req = new XMLHttpRequest(); /* e.g. Firefox */
     } catch(e) {
       try {
       req = new ActiveXObject("Msxml2.XMLHTTP");  /* some versions IE */
       } catch (e) {
         try {
         req = new ActiveXObject("Microsoft.XMLHTTP");  /* some versions IE */
         } catch (E) {
          req = false;
         }
       }
     }
     req.onreadystatechange = function() {responsefromServer(divElementId, pageErrorMessage);};
     req.open("GET",pageUrl,true);
     req.send(null);
  }

function responsefromServer(divElementId, pageErrorMessage) {
   var output = '';
   if(req.readyState == 4) {
      if(req.status == 200) {
         output = req.responseText;
         document.getElementById(divElementId).innerHTML = output;
         } else {
         document.getElementById(divElementId).innerHTML = pageErrorMessage+"\n"+output;
         }
      }
  }

/* Esta funcion es para el panel de Tabs
   En referencia del archivo informacionProcesoContratacion2.php */
/*function activeTab(tab,id,proceso)
	{
		document.getElementById("tab1").className = "";
		document.getElementById("tab2").className = "";
		document.getElementById("tab3").className = "";
        document.getElementById("tab4").className = "";
        document.getElementById("tab5").className = "";
		document.getElementById("tab"+tab).className = "active";
		if(tab == 1) // If your tabs are more, then you can use 'switch' condition instead of 'if' condition for better practice
		callPage('tab.php?var=1&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 2)
		callPage('tab.php?var=2&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 3)
		callPage('tab.php?var=3&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        else if(tab == 4)
		callPage('tab.php?var=4&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        else if(tab == 5)
		callPage('tab.php?var=5&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
	}*/
    function activeTab(idtab,tab,idSoliCompra,numTab)
	{
        for(i=1;i<=numTab;i++)
        document.getElementById("tab"+i).className = "";
    	document.getElementById("tab"+tab).className = "active";
	callPage('../ProcesoContratacion/tab.php?tab='+idtab+'&id='+idSoliCompra, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
       // document.getElementById('framerecargar').innerHTML = '<iframe width="100%" height="350" frameborder="0" scrolling="no" src="../ProcesoContratacion/linksProcesos.php?idSoliCompra='+idSoliCompra+'">';
       var link = "linksProcesos.cpe?idSoliCompra="+idSoliCompra;
       jQuery("#framerecargar").load(link);
	}
function activeTab2(idtab,tab,idSoliCompra,numTab)
	{
        for(i=1;i<=numTab;i++)
        document.getElementById("tab"+i).className = "";
    	document.getElementById("tab"+tab).className = "active";
	callPage('../ProcesoContratacion/tab.php?tab='+idtab+'&id='+idSoliCompra, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
  	}
    function activeTab3(idtab,tab,idSoliCompra,numTab)
	{
        for(i=1;i<=numTab;i++)
        document.getElementById("tab"+i).className = "";
    	document.getElementById("tab"+tab).className = "active";
		callPage('../ProcesoContratacion/tab2.php?tab='+idtab+'&id='+idSoliCompra, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
	}
function activeTabResolucion(tab,id,proceso)
	{
		document.getElementById("tab1").className = "";
		document.getElementById("tab2").className = "";
		document.getElementById("tab3").className = "";
        document.getElementById("tab4").className = "";
        //document.getElementById("tab5").className = "";
		document.getElementById("tab"+tab).className = "active";
		if(tab == 1) // If your tabs are more, then you can use 'switch' condition instead of 'if' condition for better practice
		callPage('tabRes.php?var=1&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 2)
		callPage('tabRes.php?var=2&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 3)
		callPage('tabRes.php?var=3&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        else if(tab == 4)
		callPage('tabRes.php?var=4&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        //else if(tab == 5)
		//callPage('tabRes.php?var=5&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
	}



function activeTabResolucionContratacion(tab,proceso)
	{
		document.getElementById("tab1").className = "";
		document.getElementById("tab2").className = "";
		document.getElementById("tab3").className = "";
        document.getElementById("tab4").className = "";
        //document.getElementById("tab5").className = "";
		document.getElementById("tab"+tab).className = "active";
		if(tab == 1) // If your tabs are more, then you can use 'switch' condition instead of 'if' condition for better practice
		callPage('tabRes.php?var=1&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 2)
		callPage('tabRes.php?var=2&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
		else if(tab == 3)
		callPage('tabRes.php?var=3&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        else if(tab == 4)
		callPage('tabRes.php?var=4&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
        //else if(tab == 5)
		//callPage('tabRes.php?var=5&id='+id+'&proceso='+proceso, 'content', '<img src=\"../img/loader.gif\" /> Cargando datos, Por favor espere...', 'Error in Loading page <img src=\"images/error_caution.gif\" />');
	}
/**
 * Funcion para responder los reclamos de Gestion Control
 * visibles en la pestaña de Observaciones del proceso
 * dentro de esta funcion se realiza tambien el envio de correo con archivo adjunto
 */
function responder(idSoliCompra,tipoArchivo,idExtra,codigoReclamo,enviarCorreo)
{
    var data = "idSoliCompra="+idSoliCompra+"&tipoArchivo="+tipoArchivo+"&tipoExtra="+idExtra+"&codigoReclamo="+codigoReclamo+"&enviarCorreo="+enviarCorreo;
    var clazz = "TgcReclamaciones";	 
    var action = "verificarAdjuntoRespuesta";
    ajax_call ( data, clazz, action, comprobarRespuesta);
}
function comprobarRespuesta(result,resp)
{
     if(result != "")
     {
        resultadoTerArch = result['respuestaArch'];
        if (resultadoTerArch == 'sinArchivos'){
            alert ("Recuerde que debe subir por lo menos un archivo \njustificando su respuesta");
        }else{
            var a = jQuery('#tabmenu li').length;//toma el numero id de la pestaña de observaciones
            var c =a.toString();
            alert("Ha respondido satisfactoriamente");
            //Recarga la informacion de la pestaña de observaciones para que 
            //en caso de haber respondido ya no permita responder nuevamente
            // ultimo cambio 2014-03-07
            activeTab(12,c,result['idSoliCompra'],c);
        }
     }
 }