<script setup lang="ts">
definePageMeta({
	layout: "me",
	appBack: true,
	appTitle: "FAQ",
});
</script>

<template>
  <AppPage
    with-header
    :max-width="600"
  >
    <main>
      <section>
        <h2>Le rôle de Babytroc</h2>

        <details>
          <summary>Qu'est-ce que Babytroc&nbsp;?</summary>
          <p>Babytroc est une plateforme lausannoise gratuite qui met des particuliers en relation pour se prêter du matériel de puériculture. Babytroc ne possède, ne stocke, ne vérifie et ne transporte aucun objet.</p>
        </details>

        <details>
          <summary>Pourquoi babytroc ne contrôle pas les objets&nbsp;?</summary>
          <p>Parce que les objets passent directement de main en main, sans jamais transiter par la plateforme. C’est à vous de les inspecter avant de les utiliser, en particulier pour tout ce qui touche à la sécurité de votre enfant.</p>
          <p><b>Notre conseil:</b> faites un état des lieux, prenez quelques photos de l’objet au moment de la remise et du retour.</p>
        </details>

        <details>
          <summary>Babytroc est-il responsable si un objet pose problème&nbsp;?</summary>
          <p>Non. Babytroc est un simple intermédiaire technique. L’état, la sécurité et la conformité des objets, ainsi que le déroulement du prêt, relèvent de la responsabilité du prêteur et de l’emprunteur. Babytroc ne garantit ni l’exactitude des annonces, ni l’identité ou le sérieux des membres.</p>
        </details>

        <details>
          <summary>Est-ce que babytroc peut intervenir en cas de litige&nbsp;?</summary>
          <p>Nous pouvons suspendre un compte qui ne respecte pas les règles, mais nous ne sommes ni arbitre, ni assurance. Un désaccord se règle entre les deux personnes concernées (voir <NuxtLink to="#damaged-lost-items">Objet abîmé, perdu ou non rendu</NuxtLink>).</p>
        </details>

      </section>
      <section>
        <h2>Le prêt entre particuliers</h2>

        <details>
          <summary>Comment emprunter un objet&nbsp;?</summary>
          <p>Créez un compte, publiez les objets que vous souhaitez prêter, et parcourez les annonces pour trouver ce dont vous avez besoin. Contactez le prêteur via la messagerie intégrée pour organiser l'emprunt.</p>
          <p><b>Notre conseil: </b>Ne donnez votre adresse qu’une fois le rendez-vous fixé ou retrouvez-vous dans un lieu public. Ne communiquez jamais de mot de passe ou de coordonnées bancaires.</p>
        </details>

        <details>
          <summary>Avec qui est-ce que je conclus le prêt&nbsp;?</summary>
          <p>Avec l’autre membre concerné par le prêt. En droit suisse, prêter un objet gratuitement est un «&nbsp;prêt à usage&nbsp;» (art.&nbsp;305 et suivants du Code des obligations). Le prêt existe dès que l’objet est remis, même en l’absence de toute preuve écrite ou signature.</p>
          <p><b>Notre conseil:</b> noter les coordonnées exactes du prêteur ou de l’emprunteur (nom, prénom, adresse), ainsi que son numéro de téléphone, afin de vous assurer que vous avez d’autres moyens de communication que la plateforme babytroc.ch.</p>
        </details>

        <details>
          <summary>Le prêt est-il vraiment gratuit&nbsp;?</summary>
          <p>Oui. Aucune somme ne peut être demandée pour l’usage d’un objet, ni location déguisée («&nbsp;participation aux frais&nbsp;»), ni caution. Aucun frais n’est appliqué pour publier une annonce.</p>
        </details>

        <details>
          <summary>Puis-je utiliser babytroc pour vendre ou louer&nbsp;?</summary>
          <p>Non, babytroc est réservé aux prêts gratuits entre particuliers. Sont interdits : la vente, la location, l’échange contre paiement, la publicité et les comptes de professionnels (magasins, loueurs, crèches qui équipent leurs structures).</p>
        </details>

        <details>
          <summary>Puis-je revendre un objet emprunté&nbsp;?</summary>
          <p>Non, jamais. L’objet reste la propriété du prêteur pendant toute la durée du prêt. Le revendre, le donner ou le garder est un abus de confiance et peut faire l’objet d’une plainte pénale.</p>
        </details>

        <details>
          <summary>Que se passe-t-il en cas d’usage commercial&nbsp;?</summary>
          <p>Les annonces sont retirées et le compte peut être suspendu sans préavis.</p>
        </details>

        <details>
          <summary>Que doit faire le prêteur&nbsp;?</summary>
          <ul>
            <li>Décrire l’objet honnêtement: défauts, pièces manquantes, âge, historique (ancienneté ou réparation)</li>
            <li>Publiez des photos authentiques de l’objet (pas de photos de catalogue). Ne publiez jamais de photos d’enfants. Montrez le minimum nécessaire de votre intérieur.</li>
            <li>Signaler tout défaut connu qui pourrait mettre un enfant en danger.</li>
            <li>Si disponible et utile, fournir la notice d’utilisation</li>
          </ul>
        </details>

        <details>
          <summary>Que doit faire l’emprunteur&nbsp;?</summary>
          <ul>
            <li>Utiliser l’objet normalement, selon son usage prévu et la notice du fabricant.</li>
            <li>Ne pas le prêter à son tour sans l’accord du prêteur.</li>
            <li>Assumer les petits frais d’entretien courant (nettoyage par exemple).</li>
            <li>Le rendre à la date convenue, propre et dans l’état reçu, usure normale mise à part.</li>
          </ul>
        </details>

        <details>
          <summary>Combien de temps dure un prêt&nbsp;?</summary>
          <p>Ce que vous convenez ensemble. Fixez une date de retour par écrit dans la messagerie babytroc: c’est votre meilleure preuve en cas de désaccord. Sans date convenue, le prêteur peut demander le retour à sa convenance.</p>
        </details>

      </section>
      <section>
        <h2 id="item-safety">Sécurité des objets</h2>

        <details>
          <summary>Qui vérifie qu’un objet est sûr&nbsp;?</summary>
          <p>Vous. Inspectez chaque objet avant de l’utiliser avec un enfant: solidité, fixations, freins, sangles, pièces manquantes. En cas de doute, ne l’utilisez pas.</p>
        </details>

        <details>
          <summary>Quels objets sont interdits au prêt&nbsp;?</summary>
          <ul>
            <li>Les sièges auto ayant subi un accident, trop anciens (la législation fixe un délai de 7&nbsp;ans dès la date de fabrication inscrite sur le siège auto) ou non-réglementaires en Suisse (mention ECE&nbsp;R44 ou ECE&nbsp;R129 / «&nbsp;i-Size&nbsp;»).</li>
            <li>Les casques de ski ou de vélo, pour raisons de sécurité.</li>
            <li>Les objets ayant fait l’objet d’un rappel par le fabricant ou des autorités.</li>
            <li>Les petits objets d’hygiène personnelle ou d’alimentation (tétines, biberons, téterelles, thermomètres, cuillères).</li>
            <li>Les habits quotidiens et maillots de bain (sont admis les combinaisons d’hiver, gigoteuses, autres vêtements fonctionnels).</li>
            <li>Les tire-laits pour raisons d’hygiène.</li>
            <li>Les dispositifs médicaux soumis à réglementation.</li>
            <li>Tout ce qui n’est pas du matériel de puériculture.</li>
          </ul>
        </details>

        </section>
        <section>
          <h2>Compte et données personnelles</h2>

        <details>
          <summary>Comment est créé mon compte&nbsp;?</summary>
          <p>Suivez les instructions depuis <NuxtLink to="/me/account/new">la page de connexion</NuxtLink> pour créer votre compte. Vous aurez besoin d'une adresse email valide.</p>
        </details>

        <details>
          <summary>Comment contacter un prêteur&nbsp;?</summary>
          <p>Allez sur la page de l’objet qui vous intéresse, puis utilisez le bouton «&nbsp;Demander&nbsp;» pour envoyer un message au prêteur via notre messagerie intégrée.</p>
        </details>

        <details>
          <summary>Quelles données collectez-vous&nbsp;?</summary>
          <p>Nous prenons la protection de vos données très au sérieux. Nous collectons le strict nécessaire pour les besoins de la plateforme (gestion du compte, communication entre utilisateurs et amélioration du service). Consultez notre page <NuxtLink to="/me/politics#privacy">Politique de confidentialité</NuxtLink> pour plus d’informations.</p>
        </details>

        </section>
        <section>
        <h2 id="damaged-lost-items">Objet abîmé, perdu ou non-rendu</h2>

        <details>
          <summary>L’objet m’est rendu abîmé, que faire&nbsp;?</summary>
          <ol>
            <li>Prenez des photos et écrivez à l’emprunteur dans la messagerie, en restant factuel.</li>
            <li>Cherchez un accord: réparation, remplacement ou dédommagement.</li>
            <li>L’usure normale n’est pas un dommage. L’emprunteur répond des dégâts causés par un usage anormal ou négligent.</li>
            <li>Votre assurance responsabilité civile&nbsp;(RC) privée, ou celle de l’emprunteur, peut souvent couvrir le dommage. Renseignez-vous quant aux «&nbsp;objets confiés&nbsp;» ou «&nbsp;dommages matériels à des tiers&nbsp;» auprès de vos assurances respectives.</li>
          </ol>
          <p><b>Notre conseil:</b> ne prêtez pas d’objets fragiles, de grande valeur ou auxquels vous tenez particulièrement.</p>
        </details>

        <details>
          <summary>On ne me rend pas l’objet, que faire&nbsp;?</summary>
          <ol>
            <li>Relancez par la messagerie, en rappelant la date convenue.</li>
            <li>Sans réponse après quelques jours, signalez le membre à babytroc. Nous pouvons contacter la personne par email ou suspendre son compte.</li>
            <li>Pour récupérer l’objet ou sa valeur, la démarche se fait entre vous, au besoin devant l’autorité de conciliation de votre commune ou par une plainte pénale. Babytroc ne peut pas le faire à votre place.</li>
          </ol>
          <p><b>Notre conseil:</b> au moment du prêt, notez les coordonnées exactes du prêteur ou de l’emprunteur (nom, prénom, adresse), ainsi que son numéro de téléphone, afin d’avoir d’autres moyens de communication que la plateforme babytroc.</p>
        </details>

        <details>
          <summary>Babytroc peut-il me donner les coordonnées de l’emprunteur&nbsp;?</summary>
          <p>Nous ne transmettons pas de données personnelles à un autre membre. Nous ne les communiquons qu’aux autorités, sur demande légale (police, justice).</p>
        </details>

        <details>
          <summary>J’ai abîmé ou perdu un objet emprunté, que faire&nbsp;?</summary>
          <p>Prévenez le prêteur tout de suite et proposez une solution. C’est la base de la confiance sur Babytroc. Contactez aussi votre assurance&nbsp;RC pour savoir si elle peut entrer en matière.</p>
        </details>

        </section>
        <section>
        <h2>Signaler un abus</h2>

        <details>
          <summary>Que puis-je signaler&nbsp;?</summary>
          <p>Une annonce d’objet interdit ou dangereux (voir <NuxtLink to="#item-safety">sécurité des objets</NuxtLink>), une demande d’argent, un objet non rendu, un message insultant ou insistant, un faux profil, une tentative d’arnaque, ou tout comportement inquiétant envers des enfants. </p>
        </details>

        <details>
          <summary>Comment signaler&nbsp;?</summary>
          <p>Avec le bouton «&nbsp;signaler&nbsp;» présent sur chaque annonce, profil ou conversation. Décrivez ce qui s’est passé en quelques lignes. Le membre signalé ne sait pas qui l’a signalé.</p>
        </details>

        <details>
          <summary>Que fait babytroc ensuite&nbsp;?</summary>
          <p>Nous examinons chaque signalement et pouvons retirer une annonce, avertir, suspendre ou supprimer un compte dans un délai de 72&nbsp;heures ouvrables.</p>
        </details>

        <details>
          <summary>Et en cas de danger&nbsp;?</summary>
          <p>Si vous pensez qu’un enfant est en danger ou si vous êtes victime d’une infraction, contactez directement la police&nbsp;(117). Babytroc n’est pas un service d’urgence.</p>
        </details>

      </section>
    </main>
  </AppPage>
</template>

<style scoped lang="scss">
main {
  @include flex-column;
  gap: $space-4;
  padding: $space-4;
}

section {
  @include flex-column;
  align-items: stretch;
  gap: $space-3;
  padding: $space-6 0;

  h2 {
    transition: all 0.3s ease;
    font-family: "Plus Jakarta Sans", sans-serif;
    font-size: 1.25rem;
    font-weight: 600;
    letter-spacing: -0.01em;
    margin: 0;

    &:target {
      color: $primary-500;
      text-shadow: 0 0 1rem $primary-200;
    }
  }

  a {
    color: $primary-500;
    font-weight: 600;
  }
}

details {
  background: $bg-surface;
  border-radius: $radius-md;
  box-shadow: $shadow-sm;
  overflow: hidden;


  summary {
    padding: $space-4;
    font-family: "Plus Jakarta Sans", sans-serif;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    user-select: none;
    list-style: none;

    &::-webkit-details-marker {
      display: none;
    }

    &::before {
      content: '+';
      margin-right: $space-3;
      font-size: 1.5rem;
    }
  }

  &[open] summary::before {
    content: '-';
  }

  p, ol, ul {
    margin: 0;
    padding: 0 $space-4 $space-4;
    color: $text-secondary;
    line-height: 1.6;
  }

  ol, ul {
    margin-left: 1rem;

    li {
      padding: 0.2rem 0 0.2rem 0.2rem;
    }

  }

  ol {
    list-style: decimal;
  }

  ul {
    list-style: disc;
  }
}
</style>
