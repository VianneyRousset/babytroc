<script setup lang="ts">
definePageMeta({
	layout: "me",
	appBack: true,
	appTitle: "Politiques",
});
</script>

<template>
  <AppPage
    with-header
    :max-width="600"
  >
    <main>
      <section>
        <h2 id="terms-of-use">Conditions d'utilisation</h2>
        <p><b>Babytroc est une plateforme</b> qui met en relation des particuliers pour le prêt gratuit d’articles pour bébé.</p>
        <p><b>Le prêt est gratuit</b>. Il est conclu directement entre les membres. Tout usage commercial est interdit. La communication entre utilisateurs doit rester respectueuse et bienveillante.</p>
        <p><b>Ce que je m’engage à prêter:</b> uniquement un objet pour bébé m’appartenant, complet, propre, en état de fonctionner, conforme à leur description et sans rappel connu.</p>
        <p><b>Certains objets sont exclus du prêt:</b> sièges auto trop anciens, accidentés, ou non homologués en Suisse; casques de vélo ou de ski; tire-laits et articles d’hygiène personnelle; habits du quotidien et maillots de bain; tire-laits; dispositifs médicaux; articles ayant fait l’objet d’un rappel par les autorités (voir «&nbsp;sécurité des objets&nbsp;»).</p>
        <p><b>Ce que je publie:</b> des photos et textes dont j’ai les droits, sans visage d’enfant ni adresse précise. Pas de vente, de publicité, ni de contenu offensant.</p>
        <p><b>Mon usage de l’objet emprunté:</b> je l’utilise avec soin, selon son usage prévu, et le rend à la date convenue.</p> 
        <p><b>Responsabilité:</b> babytroc ne vérifie pas les objets et ne répond ni de leur état, ni des dommages, pertes ou litiges entre les membres, dans la mesure permise par la loi. Je reste seul-e responsable de la sécurité de mon enfant.</p>
        <p><b>Modération:</b> babytroc peut masquer une annonce ou suspendre un compte qui ne respecte pas ces règles, sans préavis.</p>
        <p><b>Divers:</b> ces conditions peuvent évoluer, la version en vigueur est celle acceptée lors de l’ajout de ma dernière annonce.</p>
        <p><b>Le droit suisse est applicable</b> et le for est à Lausanne.</p> 
        <p>Babytroc n’est pas responsable des transactions entre utilisateurs.</p>
        <p>Babytroc se réserve le droit de supprimer tout contenu ne respectant pas les règles de la communauté.</p>
      </section>

      <hr class="divider">

      <section>
        <h2>Politique de confidentialité</h2>

        <h3>Collecte de données</h3>
        <p>Pour les besoins de la plateforme, nous enregistrons votre email, votre pseudo, votre quartier / code postal, vos annonces et vos messages. Nous ne demandons ni adresse postale, ni pièce d’identité, ni données sur vos enfants. Nous ne vendons ni ne partageons vos données avec personne, ni à des fins publicitaires ni à des fins statistiques. Vos données sont stockées de manière sécurisée.</p> 

        <h3>Partage d’informations</h3>
        <p>Les autres membres voient votre pseudo, votre quartier et vos annonces. Votre email n’est jamais affiché : les échanges passent par la messagerie babytroc. Notre conseil : Ne donnez votre adresse qu’une fois le rendez-vous fixé ou retrouvez-vous dans un lieu public. Ne communiquez jamais de mot de passe ou de coordonnées bancaires.</p>

        <h3>Vos droits</h3>
        <p>Selon la loi fédérale sur la protection des données, vous pouvez demander à consulter, corriger ou supprimer vos données et supprimer votre compte à tout moment.</p>
      </section>

    </main>
  </AppPage>
</template>

<style scoped lang="scss">
main {
  @include flex-column;
  gap: 0;
  padding: $space-4;
}

.divider {
  border: none;
  border-top: 1px solid $divider;
  margin: $space-2 0;
}

section {
  @include flex-column;
  align-items: stretch;
  gap: $space-3;
  padding: $space-6 0;

  h2 {
    font-family: "Plus Jakarta Sans", sans-serif;
    font-size: 1.25rem;
    font-weight: 600;
  }

  p {
    color: $text-secondary;
  }
}
</style>
