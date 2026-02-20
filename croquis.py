import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(8, 6))

# Dibujar la calle
ax.add_patch(patches.Rectangle((0, 2), 10, 4, color='gray', alpha=0.3))
plt.plot([0, 10], [4, 4], 'w--', lw=2) # Línea divisoria

# Dibujar banquetas
ax.add_patch(patches.Rectangle((0, 0), 10, 2, color='beige'))
ax.add_patch(patches.Rectangle((0, 6), 10, 2, color='beige'))

# Vehículo A (Tsuru Verde) - Estacionado a la derecha
# Posición: (4, 2.2)
ax.add_patch(patches.Rectangle((4, 2.1), 2, 0.8, color='green', label='Vehículo A (Tsuru)'))
# Puerta abierta del conductor (izquierda del vehículo, hacia el carril)
plt.plot([4, 3.5], [2.9, 3.4], color='green', lw=3) 

# Vehículo B (Motocicleta) - Circulando
# Flecha de movimiento
plt.arrow(1, 3.5, 2, 0, head_width=0.2, head_length=0.3, fc='blue', ec='blue', label='Movimiento Moto')
# Punto de impacto
plt.scatter([3.5], [3.4], color='red', s=100, zorder=5, label='Punto de Impacto')

# Etiquetas y anotaciones
plt.text(4.5, 2.4, 'Vehículo A\n(Estacionado)', fontsize=10, color='white', fontweight='bold')
plt.text(1, 3.7, 'Motocicleta', fontsize=10, color='blue', fontweight='bold')
plt.text(3.6, 3.6, 'Puerta Abierta', fontsize=9, color='darkred')

# Títulos
plt.title('Croquis Técnico de Siniestro #07DF0F46\nCalle 14 de Febrero, Tlaquepaque', fontsize=12)
plt.xlim(0, 10)
plt.ylim(0, 8)
plt.axis('off')

plt.savefig('/root/.openclaw/workspace/croquis_siniestro.png', bbox_inches='tight')
