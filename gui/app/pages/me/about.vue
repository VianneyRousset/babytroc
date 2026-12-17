<script setup lang="ts">
definePageMeta({
	layout: "me",
	appBack: true,
	appTitle: "A propos",
});
</script>

<template>
  <AppPage
    with-header
    :max-width="600"
  >
    <main>
      <PanelBanner>
        <template #icon>
          <img src="/babytroc-logo-name.svg" />
        </template>
        <p class="tagline">La plateforme de prêt gratuit d’articles pour bébé</p>
      </PanelBanner>

      <section>
        <h2>Mission</h2>
        <p>Babytroc est né d’une idée simple: les enfants grandissent vite, mais leurs affaires peuvent encore servir. La mission de babytroc est de faciliter le prêt gratuit d’objets pour bébé: davantage de place dans la cave pour les prêteurs, moins de dépenses pour les emprunteurs... et pour tous: une charge mentale divisée par deux!</p>
        <p>Un cododo, une baignoire pour bébé, un transat, tapis d’éveil ou coussin d’allaitement... Toutes ces affaires de bébé qu’on utilise quelques mois et qui restent ensuite des mois ou des années dans la cave... pourraient tout aussi bien rendre service au nouveau bébé des amis ou des voisins.</p>
        <p>Mais jeune parent, prêter à droite à gauche, ça veut souvent dire plus de charge mentale... Avec babytroc, tout est sous contrôle : qu’ai-je prêté, à qui et depuis quand.</p>
        <p>Même si vous ne prêtez qu’à vos proches, c’est le moyen le plus simple de garder une trace.</p>
      </section>

      <hr class="divider">

      <section>
        <h2>Comment ça marche</h2>
        <ol>
          <li>Publiez vos objets pour bébé que vous n’utilisez pas actuellement et commencez à les prêter à vos voisins</li>
          <li>Empruntez ce dont vous avez besoin près de chez vous</li>
          <li>Restituez l’objet à la date convenue avec l’autre membre</li>
        </ol>
      </section>

      <hr class="divider">

      <section>
        <h2>Nos valeurs</h2>
        <p><b>Confiance:</b> Babytroc souhaite créer une communauté fondée sur la confiance entre parents.</p>
        <p><b>Durabilité:</b> Babytroc permet de donner une seconde vie aux objets, plutôt que d’acheter du neuf.</p>
        <p><b>Communauté:</b> Babytroc connecte les familles à l’échelle locale et renforce les liens de voisinage.</p>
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

.tagline {
  text-align: center;
  color: $text-secondary;
  font-size: 0.95rem;
  line-height: 1.5;
  margin: 0;
}

:deep(.PanelBanner) {
  padding: 3rem 0;

  h1 {
    margin-bottom: 0.75em;
  }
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
    line-height: 1.6;
  }

  li {
    color: $text-secondary;
    line-height: 1.6;
  }

  ol {
    margin-left: 2rem;
    list-style: decimal;
  }

  ul {
    list-style: disc;
  }

}
</style>
