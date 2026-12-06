import math
import pathlib
import build123d as b3d

sobreposicao = 1e-2

haste_altura = 150
conjunto_altura = 165

junta_altura = 4
base_raio = 27
base_altura = conjunto_altura - junta_altura - haste_altura + sobreposicao

haste_dist_baixo = 12 - sobreposicao
haste_dist_alto = 16

haste_voltas = 1

haste_raio = 4.0
haste_raios = [
    ( 0.0, haste_raio + 23 - haste_dist_baixo + 3 ),
    ( 0.1, haste_raio + 2 ),
    ( 0.2, haste_raio ),
    ( 0.4, haste_raio ),
    ( 0.6, haste_raio ),
    ( 0.7, haste_raio ),
    ( 0.8, haste_raio ),
    ( 1.0, haste_raio + 2 )
]

def r( h ):
    retval = haste_dist_baixo + ( haste_dist_alto - haste_dist_baixo ) * h / haste_altura
    retval *= ( 1 +  math.exp( -( h - 0.7 * haste_altura ) ** 2 / 500  ) )
    return retval

haste_controles = 10 * haste_voltas

controles = [ ( 0, haste_dist_baixo, 0 ) ]
for i in range( 1, haste_controles ):

    theta = haste_voltas * 2 * math.pi * i / ( haste_controles - 1 )
    h = haste_altura * i / ( haste_controles - 1 )
    controles.append(
        ( r( h ) * math.sin( theta ), r( h ) * math.cos( theta ), h )
    )

trajetoria = b3d.Spline( *controles )

perfis = []
for t, raio in haste_raios:
    centro = trajetoria @ t
    perfil = b3d.Pos( centro ) * b3d.Circle( raio )
    perfis.append( perfil )

haste = b3d.sweep(
    perfis,
    trajetoria,
    multisection = True,
    normal = ( 0, 0, 1 )
)

numero_hastes = 6
passo_angular = 360 / numero_hastes

copias = []
for i in range( 1, numero_hastes ):
    rotacao = b3d.Rot( Z = i * passo_angular )
    copias.append( rotacao * haste )

alinhamento = ( b3d.Align.CENTER, b3d.Align.CENTER, b3d.Align.MIN )
base = b3d.Pos( 0, 0, -base_altura + sobreposicao ) * b3d.Cylinder( base_raio, base_altura, align = alinhamento )

junta_lado = 60
z_placa = haste_altura - sobreposicao
placa = b3d.Pos( 0, 0, z_placa ) * b3d.Box(
    junta_lado,
    junta_lado,
    junta_altura + sobreposicao,
    align = alinhamento,
)

furo = b3d.CounterSinkHole(
    radius = 2.25,
    counter_sink_radius = 4.25,
    counter_sink_angle = 90,
    depth = junta_altura + 1,
)

furo_pos = junta_lado / 2 - 8
furos = [
    b3d.Pos( x, y, z_placa ) * b3d.Rot( X = 180 ) * furo
    for x in ( -furo_pos, furo_pos )
    for y in ( -furo_pos, furo_pos )
]

placa = placa.cut( *furos )

nucleo_lado = 13
nucleo_altura = conjunto_altura - base_altura + sobreposicao
nucleo_giro = -360 * haste_voltas * nucleo_altura / haste_altura

nucleo = b3d.Solid.extrude_linear_with_rotation(
    b3d.Rectangle( nucleo_lado, nucleo_lado ).face(),
    ( 0, 0, 0 ),
    ( 0, 0, nucleo_altura ),
    nucleo_giro,
)

pe = haste.fuse( base, *copias, placa, nucleo )

anel = b3d.Pos( 0, 0, -1 ) * (
    b3d.Cylinder( 40, 50, align = alinhamento )
    - b3d.Cylinder( base_raio, 50, align = alinhamento )
)

pe = pe.cut( anel )

destino = pathlib.Path( __file__ ).with_suffix( ".stl" )
temporario = destino.with_suffix( ".tmp.stl" )

if not b3d.export_stl( pe, temporario ):
    raise RuntimeError( "Falha ao exportar o STL." )

temporario.replace( destino )
