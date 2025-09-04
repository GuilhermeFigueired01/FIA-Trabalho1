import gymnasium as gym
import numpy as np
import pygame

ENABLE_WIND = False
WIND_POWER = 15.0
TURBULENCE_POWER = 0.0
GRAVITY = -10.0
#RENDER_MODE = 'human'
RENDER_MODE = None #seleccione esta opção para não visualizar o ambiente (testes mais rápidos)
EPISODES = 1000
CONTADOR = 0

env = gym.make("LunarLander-v3", render_mode =RENDER_MODE, 
    continuous=True, gravity=GRAVITY, 
    enable_wind=ENABLE_WIND, wind_power=WIND_POWER, 
    turbulence_power=TURBULENCE_POWER)


def check_successful_landing(observation):
    x = observation[0]
    vy = observation[3]
    theta = observation[4]
    contact_left = observation[6]
    contact_right = observation[7]

    legs_touching = contact_left == 1 and contact_right == 1

    on_landing_pad = abs(x) <= 0.2

    stable_velocity = vy > -0.2
    stable_orientation = abs(theta) < np.deg2rad(20)
    stable = stable_velocity and stable_orientation
    
 
    if legs_touching and on_landing_pad and stable:
        print("Aterragem bem sucedida!")
        
        
        return True
    
    print("Aterragem falhada!")        
    return False
        
def simulate(steps=1000,seed=None, policy = None):    
    observ, _ = env.reset(seed=seed)
    for step in range(steps):
        action = policy(observ)
        #action = keyboard_agent(observ)

        observ, _, term, trunc, _ = env.step(action)

        if term or trunc:
            break
    

    success = check_successful_landing(observ)
    
    return step, success



#Perceptions
##TODO: Defina as suas perceções aqui
#observation[0]->corresponde a posição da nave no eixo horizontal, negativa para a esquerda e positiva para a direita
#observation[1]->corresponde a posição da nave no eixo vertical, sempre valores positivos e aumenta à medida que nos afastamos do solo
#observation[2]->corresponde à velocidade da nave no eixo vertical, negativa se o sentido for para a esquerda e positiva se o sentido for para a direita
#observation[3]->indica a velocidade vertical da nave,positiva se o sentido da velocidade for de baixo para cima e negativa se o sentido for de cima para baixo
#observation[4]->indica a orientação angular da nave,mais inclinada para a direita orientação negativa e para a esquerda orientação positiva
#observation[5]->indica a velocidade angular da nave, positiva no sentido da direita para a esquerda e negativa no sentido da esquerda para a direita
#observation[6]->indica se a perna esquerda está em contacto com o solo, em contacto fica a 1 sem estar em contacto fica a 0
#observation[7]->indica se a perna direita da nave está em contacto com o solo, em contacto fica a 1 sem estar em contacto fica a 0

def perceptions(observation,action):
    if(observation[1]>1.399):#deixar a nave descer mais rápido 
        comandarMotorMeio(action,0.0)#não faz nada ao motor central
    else:
        comandarMotorMeio(action,0.15)#acelarar um pouco o motor centarl da nave
    #nave andou de mais para a direita
    if    abs(observation[0]) <= 0.2: #caso para o meio das bandeiras
        
        if observation[4] != 0:
            if observation[4] > 0: #caso em que a inclinação é mais para a esquerda 
                ligarMotorEsquerda(action)# ligar o motor da esquerda
            else:
                ligarMotorDireita(action)#caso em que a inclinação é mais para a direita ligar o motor da direita 
        
        if observation[3] > 0: #caso em que a velocidade vertical fica positiva
            aumentarPotenciaMotorMeio(action,-0.2) #diminuir a potencia do motor central
        if observation[3] <-0.2:#caso em que a velocidade vertical fica menor que o valor permitido 
            aumentarPotenciaMotorMeio(action,0.01)#aumento da potencia do motor central

        if observation[6] == 1 and observation[7] == 1 :#caso em que ambas as pernas aterram
            comandarMotorMeio(action,0.0)#desligar o motor central
            desativarMotordosLados(action)#desligar os motores laterais
        
    if observation[0]>0.2:#caso em que a nave está mais para a direita das bandeiras
        if observation[1]<0.3:#caso em que a nave está muito próxima ao solo
            aumentarPotenciaMotorMeio(action,0.01)#aumentar a potencia do motor central
        if observation[3]>0:#caso em que a velocidade vertical assume valores positivos
            aumentarPotenciaMotorMeio(action,-0.05)#diminuir gradualmente a potencia do motor do meio
        if observation[3]<-0.2:#caso em que a nave está a cair com velocidade superior aquela que é suposta
            aumentarPotenciaMotorMeio(action,0.01)#aumentar ligeiramente a velocidade do motor centarl
       
        if observation[2]<0:#caso em que a velocidade está a favor do movimento que é suposto
            if abs(observation[4])>np.deg2rad(16):     #é necessário estabilizar a nave
                if observation[4] > 0: 
                    ligarMotorEsquerda(action)
                else:
                    ligarMotorDireita(action)
        else:  
            if abs(observation[4]) <  np.deg2rad(16):#caso em que a velocidade não está a favor do movimento que é suposto
                ligarMotorDireita(action)#aplicar força no motor do modo a alterar o sentido da velocidade
            else:#caso o módolo da nave esteja a ultrapassar o limite do angulo definido deve se estabilizar a nave
                if observation[4] > 0:
                    ligarMotorEsquerda(action)
                else:
                    ligarMotorDireita(action)

    if observation[0] < -0.2:#Nave andou para a esquerda

        if observation[1] < 0.3: #nave mais proxima do chão
            aumentarPotenciaMotorMeio(action,0.01)

        if observation[3] > 0: #nave com velocidade  para subir
            aumentarPotenciaMotorMeio(action,-0.05) #diminuir a potencia

        if observation[3] < -0.2: #nave a descer muito rápido
            aumentarPotenciaMotorMeio(action,0.01,) #aumentar a potencia

        if observation[2]>0:#velocidade positiva
            if abs(observation[4]) > np.deg2rad(16): #endireitar a nave
                if observation[4] > 0:
                    ligarMotorEsquerda(action) 
                else:
                    ligarMotorDireita(action) 
        else:# velocidade negativa
            if abs(observation[4]) < np.deg2rad(16) : # se a nave estiver estável trazer nave para o centro das bandeiras
                ligarMotorEsquerda(action)
            else:
                if observation[4] > 0: #caso contrário endireitar a nave
                    ligarMotorEsquerda(action)
                else:
                    ligarMotorDireita(action)
    #print('observação:',observation)

    
                
    return action




#Actions
##TODO: Defina as suas ações aqui
def ligarMotorEsquerda(action):
    action[1]+=0.501
    return 
    
def ligarMotorDireita(action):
    action[1]+= -0.501
    return 
   
def comandarMotorMeio(action,value):
    action[0]=value
    return 
def aumentarPotenciaMotorMeio(action,quantidade):
    action[0]+=quantidade
    return 

def desativarMotordosLados(action):
    action[1]=0
    return 

      








def reactive_agent(observation):
    ##TODO: Implemente aqui o seu agente reativo
    ##Substitua a linha abaixo pela sua implementação
    action = np.array([0.0, 0.0]) #criação do array da ação que é passado como parametro
    perceptions(observation,action)
    #action = env.action_space.sample()
    return action 
    
    
def keyboard_agent(observation):
    action = [0,0] 
    keys = pygame.key.get_pressed()
    
    print('observação:',observation)

    if keys[pygame.K_UP]:  
        action =+ np.array([1,0])
    if keys[pygame.K_LEFT]:  
        action =+ np.array( [0,-1])
    if keys[pygame.K_RIGHT]: 
        action =+ np.array([0,1])

    return action
    

success = 0.0
steps = 0.0
for i in range(EPISODES):
    print("-------------------------------------------------------------------------------------------------------------------------------")
    st, su = simulate(steps=1000000, policy=reactive_agent)
    

    if su:
        steps += st
    success += su
    
    if su>0:
        print('Média de passos das aterragens bem sucedidas:', steps/success*100)
    print('Taxa de sucesso:', success/(i+1)*100)
    

