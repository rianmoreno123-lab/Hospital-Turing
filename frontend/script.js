//logica pra fazer de escolha de perfil//
const botoesPerfil = document.querySelectorAll('.perfil'); //busca todos os elemetos da clase perfil
                                                           //pegando os 4 baotoes devolvendo uma lista, cosnt gaurda essa lista 
botoesPerfil.forEach(function(botao) {
    botao.addEventListener('click', function() { //percorre a lista de botoes e o que for clicado e selcionado
                                                
        botoesPerfil.forEach(function(b) {  //inativa todos os botoes
            b.classList.remove('ativo');
        });
        
        //coloca como escolhido apenas no botão que foi clicado
        botao.classList.add('ativo');
    });
});


const formLogin = document.querySelector('form'); //formulário de login

formLogin.addEventListener('submit', function(evento) {  //o cosnt pega o formulario da pagina assim que o user clicar em entrar 
    evento.preventDefault(); 

    const email = document.getElementById('email').value; //pega dos valores digitados
    const senha = document.getElementById('senha').value;

    const botaoSelecionado = document.querySelector('.perfil.ativo'); //ele vai olhar o perfil aque ta ativo 
    const perfilEscolhido = botaoSelecionado.getAttribute('data-perfil'); //pega o tipo de user data perfil guarda ele 

    if (email === '' || senha === '') {
        alert('Por favor, preencha o e-mail e a senha!');
        return; 
    }//se nada for digitado, ou seja vazio e é apertado entra, a mensagem acima aparece

    fetch('http://127.0.0.1:8000/login', { //aqui ele faz uma requisição para o backend o endereço e o meu localhost
        method: 'POST', //metodo para enviar os dados de login 
        headers: { 'Content-Type': 'application/json' }, //e JSON
        body: JSON.stringify({ email: email, senha: senha, cargo: perfilEscolhido }) //o obejto vira texto JSON 
    })
    .then(function(resposta) {
        if (!resposta.ok) {
            return resposta.json().then(function(erro) {
                alert(erro.detail);
            }); //se houve resposta da statu de sucesso cod 200 se nao apresenta erro
        }
        localStorage.setItem('emailUsuarioLogado', email); //salva o email no local storange para  o jsadm utilizar, para saber o nome e ir para a pagina correta 
        const destinos = {
            administrador: 'admin.html',  //busca a pagina certa para continuar o login, no caso so temos o ADM
            paciente: 'paciente.html',
            profissional: 'profissional.html',
            atendente: 'atendente.html'
        };
        window.location.href = destinos[perfilEscolhido]; //redireciona o navegador para a pagina escolhida acima 
    })
    .catch(function() {
        alert('Não foi possível conectar com o servidor'); //caso ocorra um erro seja por falha de conheção ou no BD a esse retorno 
    });
});
