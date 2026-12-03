
window.addEventListener('DOMContentLoaded', async function() {
//depois que a pagina e carrgada dispara um comando para pegar o email que ficou salvo la da pagina de login     

    const emailLogado = localStorage.getItem('emailUsuarioLogado');
    const spanNome = document.getElementById('nome-admin'); //guarda que o cosnt ira receber para passar para o html depois

    
    if (!emailLogado) {
        alert("Você precisa fazer login primeiro!");
        window.location.href = "index.html";
        return;
    }

    try {
       
        const resposta = await fetch(`http://127.0.0.1:8000/usuarios/${emailLogado}`); //conexão com o BD
        
        if (resposta.ok) {
            const dadosUsuario = await resposta.json();
            
            
            spanNome.textContent = dadosUsuario.nome; //pega o nome
            

        } else {
          
            console.error("Usuário não encontrado no banco.");
            spanNome.textContent = "Administrador"; //se der erro de busca
        }
    } catch (erro) {
        
        console.error("Erro de conexão com o servidor:", erro);
        spanNome.textContent = "Servidor Offline"; //ou servidor de erro
    }
});


const listaTabela = document.getElementById('lista-pacientes');
//busca e exibe todos os pacientes
async function carregarPacientes() {
    try {
        const resposta = await fetch('http://127.0.0.1:8000/pacientes');
        const pacientes = await resposta.json();
        
        listaTabela.innerHTML = ''; 

        if (pacientes.length === 0) {
            listaTabela.innerHTML = '<tr><td colspan="6" style="padding: 15px; text-align: center;">Nenhum paciente cadastrado.</td></tr>';
            return; //caso BD nao tenha ninguem exibe isso 
        }

        
        pacientes.forEach(function(paciente) {
            const linha = document.createElement('tr'); //linha para cada paciente

        
            const dataFormatada = paciente.dataNascimento 
                ? paciente.dataNascimento.split('-').reverse().join('/')  //inverte a data para o padrão br
                : '-';
            //coloca os dados do paciente que irão aparecer na tabela
            linha.innerHTML = ` 
                <td>${paciente.nome}</td>
                <td>${paciente.cpf}</td>
                <td>${dataFormatada}</td>
                <td>${paciente.telefone || '-'}</td>
                <td>${paciente.endereco || '-'}</td>
                <td class="texto-centro">
                    <button onclick="prepararEdicao(${paciente.codigo})" class="btn-tabela btn-editar">
                        <span class="material-symbols-outlined">edit</span>
                    </button>
                    <button onclick="deletarPaciente(${paciente.codigo})" class="btn-tabela btn-excluir">
                        <span class="material-symbols-outlined">delete</span>
                    </button>
                </td>
            `;
            listaTabela.appendChild(linha);
        });
    } catch (erro) {
        console.error("Erro ao listar:", erro);
        alert("Erro ao carregar a lista de pacientes.");
    }
}


const modalPaciente = document.getElementById('modal-paciente');
const formPaciente = document.getElementById('form-paciente');
const btnNovoPaciente = document.getElementById('btn-novo-paciente');
const btnFecharModalPaciente = document.getElementById('btn-fechar-modal-paciente');


btnNovoPaciente.addEventListener('click', function() {
    formPaciente.reset();
    document.getElementById('id-paciente-edicao').value = ''; // Limpa o ID
    document.getElementById('titulo-modal-paciente').textContent = 'Novo Paciente';
    modalPaciente.classList.remove('escondido');
});


btnFecharModalPaciente.addEventListener('click', function() {
    modalPaciente.classList.add('escondido');
});

formPaciente.addEventListener('submit', async function(e) {
    e.preventDefault();

    const idEdicao = document.getElementById('id-paciente-edicao').value;
    
    //pacote de dados
    const dados = {
        nome: document.getElementById('p-nome').value,
        cpf: document.getElementById('p-cpf').value,
        dataNascimento: document.getElementById('p-dataNascimento').value,
        telefone: document.getElementById('p-telefone').value,
        endereco: document.getElementById('p-endereco').value
    };

    try {
        const url = idEdicao ? `http://127.0.0.1:8000/pacientes/${idEdicao}` : 'http://127.0.0.1:8000/pacientes';
        const metodo = idEdicao ? 'PUT' : 'POST'; //dependendo do que vc faz em paciente ou ele atualiza ou ele cria 
                                                 //assim ele faz conexão com o BD e cria um novo paciente ou atualiza 
        const resposta = await fetch(url, {
            method: metodo,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados)
        });

        if (resposta.ok) {
            alert('Paciente salvo com sucesso!');
            modalPaciente.classList.add('escondido');
            carregarPacientes(); // Atualiza a tabela na tela
        } else {
            const erro = await resposta.json();
            alert('Erro: ' + erro.detail);
        }
    } catch (erro) {
        alert('Erro de conexão com o servidor.');
    }
});

window.prepararEdicao = async function(id) {
    try {
       
        const resposta = await fetch(`http://127.0.0.1:8000/pacientes/${id}`);
        const paciente = await resposta.json();


        document.getElementById('id-paciente-edicao').value = paciente.codigo;
        document.getElementById('p-nome').value = paciente.nome;
        document.getElementById('p-cpf').value = paciente.cpf;
        document.getElementById('p-dataNascimento').value = paciente.dataNascimento;
        document.getElementById('p-telefone').value = paciente.telefone || '';
        document.getElementById('p-endereco').value = paciente.endereco || '';

        document.getElementById('titulo-modal-paciente').textContent = 'Editar Paciente';
        modalPaciente.classList.remove('escondido');
    } catch (erro) {
        alert("Erro ao buscar dados do paciente.");
    }
};


window.deletarPaciente = async function(id) {
    
    if (!confirm("Tem certeza que deseja excluir este paciente?")) return;

    try {
        const resposta = await fetch(`http://127.0.0.1:8000/pacientes/${id}`, {
            method: 'DELETE'
        });

        if (resposta.ok) {
            alert("Paciente excluído!");
            carregarPacientes(); // atualiza a tabela
        } else {
            const erro = await resposta.json();
            alert("Erro ao excluir: " + erro.detail);
        }
    } catch (erro) {
        alert("Erro de conexão.");
    }
};
//carregar a tabela quando a página abrir
carregarPacientes();

//Logica para vincular, listar, alterar ou excluir um funcionario de um atendimento

const linkPacientes = document.getElementById('link-pacientes');
const linkParticipacoes = document.getElementById('link-participacoes');
const secaoPacientes = document.getElementById('secao-pacientes');
const secaoParticipacoes = document.getElementById('secao-participacoes');

// Navegação entre abas
linkPacientes.addEventListener('click', function(e) {
    e.preventDefault();
    secaoPacientes.classList.remove('escondido');
    secaoParticipacoes.classList.add('escondido');
    carregarPacientes();
});

linkParticipacoes.addEventListener('click', function(e) {
    e.preventDefault();
    secaoPacientes.classList.add('escondido');
    secaoParticipacoes.classList.remove('escondido');
    carregarParticipacoes();
});

// Elementos do Modal de Participação
const modalParticipacao = document.getElementById('modal-participacao');
const formParticipacao = document.getElementById('form-participacao');
const btnNovaParticipacao = document.getElementById('btn-nova-participacao');
const btnFecharModalParticipacao = document.getElementById('btn-fechar-modal-participacao');
const listaParticipacoes = document.getElementById('lista-participacoes');

// Variáveis para guardar as chaves compostas durante a edição
let editandoAtendimento = null;
let editandoFuncionario = null;

// Abrir modal para NOVA participação
btnNovaParticipacao.addEventListener('click', function() {
    formParticipacao.reset();
    editandoAtendimento = null;
    editandoFuncionario = null;
    
    // Libera a edição dos IDs para novos cadastros
    document.getElementById('at-codAtendimento').disabled = false;
    document.getElementById('at-codFuncionario').disabled = false;
    
    document.getElementById('titulo-modal-participacao').textContent = 'Nova Participação';
    modalParticipacao.classList.remove('escondido');
});

// Fechar modal
btnFecharModalParticipacao.addEventListener('click', function() {
    modalParticipacao.classList.add('escondido');
});

// Listar Participações
async function carregarParticipacoes() {
    try {
        const resposta = await fetch('http://127.0.0.1:8000/participacoes-atendimento');
        const participacoes = await resposta.json();
        
        listaParticipacoes.innerHTML = '';

       if (participacoes.length === 0) {
    listaParticipacoes.innerHTML = '<tr><td colspan="6" class="texto-centro" style="padding: 15px;">Nenhuma participação cadastrada.</td></tr>';
    return;
}

            participacoes.forEach(function(participacao) {
            const linha = document.createElement('tr');
            
            linha.innerHTML = `
                <td><strong>ID: ${participacao.codAtendimento}</strong></td>
                <td>${participacao.statusAtendimento}</td>
                <td>${participacao.descricaoAtendimento || '-'}</td>
                <td>${participacao.codFuncionario}</td>
                <td>${participacao.nomeFuncionario}</td>
                <td>${participacao.cargoFuncionario}</td>
                <td>${participacao.especialidadeFuncionario || '-'}</td>
                <td>${participacao.papelNoAtendimento}</td>
                <td>${participacao.horasTrabalhadas}h</td>
                <td class="texto-centro">
                    <button onclick="prepararEdicaoParticipacao(${participacao.codAtendimento}, ${participacao.codFuncionario}, '${participacao.papelNoAtendimento}', ${participacao.horasTrabalhadas})" class="btn-tabela btn-editar">
                        <span class="material-symbols-outlined">edit</span>
                    </button>
                    <button onclick="deletarParticipacao(${participacao.codAtendimento}, ${participacao.codFuncionario})" class="btn-tabela btn-excluir">
                        <span class="material-symbols-outlined">delete</span>
                    </button>
                </td>
            `;
            listaParticipacoes.appendChild(linha);
        });
    } catch (erro) {
        console.error("Erro ao listar participações:", erro);
    }
}

// salvar participação 
formParticipacao.addEventListener('submit', async function(e) {
    e.preventDefault();

    const dados = {
        codAtendimento: parseInt(document.getElementById('at-codAtendimento').value),
        codFuncionario: parseInt(document.getElementById('at-codFuncionario').value),
        papelNoAtendimento: document.getElementById('at-papel').value,
        horasTrabalhadas: parseFloat(document.getElementById('at-horas').value)
    };

    try {
        let url = 'http://127.0.0.1:8000/participacoes-atendimento';
        let metodo = 'POST';

        // Se estamos editando, a URL muda e precisamos mandar apenas os dados editáveis
        if (editandoAtendimento && editandoFuncionario) {
            url = `http://127.0.0.1:8000/participacoes-atendimento/${editandoAtendimento}/${editandoFuncionario}`;
            metodo = 'PUT';
        }

        const resposta = await fetch(url, {
            method: metodo,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dados)
        });

        if (resposta.ok) {
            alert('Participação salva com sucesso!');
            modalParticipacao.classList.add('escondido');
            carregarParticipacoes();
        } else {
            const erro = await resposta.json();
            alert('Erro: ' + erro.detail);
        }
    } catch (erro) {
        alert('Erro de conexão com o servidor.');
    }
});

// Edição da participação 
window.prepararEdicaoParticipacao = function(codAtendimento, codFuncionario, papel, horas) {
    editandoAtendimento = codAtendimento;
    editandoFuncionario = codFuncionario;

    document.getElementById('at-codAtendimento').value = codAtendimento;
    document.getElementById('at-codFuncionario').value = codFuncionario;
    document.getElementById('at-papel').value = papel;
    document.getElementById('at-horas').value = horas;

    // Bloqueia a edição dos IDs (chaves primárias da tabela associativa)
    document.getElementById('at-codAtendimento').disabled = true;
    document.getElementById('at-codFuncionario').disabled = true;

    document.getElementById('titulo-modal-participacao').textContent = 'Editar Participação';
    modalParticipacao.classList.remove('escondido');
};

// Deletar participação
window.deletarParticipacao = async function(codAtendimento, codFuncionario) {
    if (!confirm("Tem certeza que deseja remover esta participação?")) return;

    try {
        const resposta = await fetch(`http://127.0.0.1:8000/participacoes-atendimento/${codAtendimento}/${codFuncionario}`, {
            method: 'DELETE'
        });

        if (resposta.ok) {
            alert("Participação removida!");
            carregarParticipacoes();
        } else {
            const erro = await resposta.json();
            alert("Erro ao excluir: " + erro.detail);
        }
    } catch (erro) {
        alert("Erro de conexão.");
    }
};
