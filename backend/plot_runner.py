import io
import base64
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns

# Configurar matplotlib para que no intente usar un entorno gráfico interactivo (GUI)
matplotlib.use('Agg')

def generate_plot(plot_type: str, x_data: list, y_data: list = None, fmt: str = None) -> str:
    """
    Genera un gráfico según el tipo solicitado y devuelve su representación en Base64.
    """
    # Limpiar cualquier figura previa
    plt.clf()
    plt.close('all')
    
    fig, ax = plt.subplots(figsize=(6, 4))
    
    try:
        if plot_type == 'pie':
            # Para pie chart usualmente se pasa una lista 1D en x_data
            ax.pie(x_data)
            
        elif plot_type == 'scatter':
            if y_data:
                ax.scatter(x_data, y_data)
            else:
                raise ValueError("Se requieren datos X e Y para un scatter plot.")
                
        elif plot_type == 'boxplot':
            ax.boxplot(x_data)
            
        elif plot_type == 'hist':
            ax.hist(x_data)
            
        elif plot_type == 'plot':
            if y_data:
                if fmt:
                    ax.plot(x_data, y_data, fmt)
                else:
                    ax.plot(x_data, y_data)
            else:
                if fmt:
                    ax.plot(x_data, fmt)
                else:
                    ax.plot(x_data)
                    
        elif plot_type == 'subplot_demo':
            # Cierra la figura anterior ya que usaremos subplots
            plt.close(fig)
            fig = plt.figure(figsize=(10, 4))
            
            # Subplot 1
            ax1 = fig.add_subplot(1, 2, 1)
            ax1.plot(x_data, y_data, 'r--')
            
            # Subplot 2
            ax2 = fig.add_subplot(1, 2, 2)
            ax2.hist(y_data)
            
        else:
            raise ValueError(f"Tipo de gráfico desconocido: {plot_type}")
            
        # Guardar la figura en memoria
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight')
        buf.seek(0)
        
        # Convertir a Base64
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
        return image_base64
        
    except Exception as e:
        # En caso de error, limpiar e intentar propagarlo
        plt.close('all')
        raise e
    finally:
        plt.close('all')
