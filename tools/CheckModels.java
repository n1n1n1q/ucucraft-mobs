import java.nio.charset.StandardCharsets;
import java.util.zip.ZipFile;
import java.lang.reflect.Proxy;
import java.util.List;
import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.BetterModelPlatform;
import kr.toxicity.model.api.data.raw.ModelData;
import kr.toxicity.model.api.data.blueprint.BlueprintElement;
import kr.toxicity.model.api.data.blueprint.BlueprintElement.Group;

class CheckModels {
    // The model parser initializes bone tags with a platform-specific empty item.
    private static <T> T stub(Class<T> type) {
        return type.cast(Proxy.newProxyInstance(type.getClassLoader(), new Class<?>[]{type}, (obj, method, args) -> {
            Class<?> result = method.getReturnType();
            if (result == boolean.class) return false;
            if (result == int.class) return 3;
            if (result.isInterface()) return stub(result);
            return null;
        }));
    }

    private static int count(List<? extends BlueprintElement> elements) {
        int total = 0;
        for (var element : elements) if (element instanceof Group group) total += 1 + count(group.children());
        return total;
    }

    public static void main(String[] args) throws Exception {
        BetterModel.register(stub(BetterModelPlatform.class));
        int checked = 0, bones = 0;
        try (var zip = new ZipFile(args[0])) {
            for (var file : zip.stream().filter(f -> f.getName().endsWith(".bbmodel")).toList()) {
                String model = file.getName().substring("BetterModel/models/".length()).replace(".bbmodel", "");
                String json = new String(zip.getInputStream(file).readAllBytes(), StandardCharsets.UTF_8);
                var data = ModelData.GSON.fromJson(json, ModelData.class);
                data.assertSupported();
                var result = data.loadBlueprint(model, true);
                if (!result.errors().isEmpty()) throw new IllegalArgumentException(model + " " + result.errors());
                var blueprint = result.blueprint();
                var clips = blueprint.animations();
                for (String clip : List.of("idle", "walk", "hurt", "death"))
                    if (!clips.containsKey(clip))
                        throw new IllegalArgumentException(model + " has no " + clip);
                if (model.endsWith("_creeper") && !clips.containsKey("swell"))
                    throw new IllegalArgumentException(model + " cannot swell");
                bones += count(blueprint.elements());
                checked++;
            }
        }
        if (checked != Integer.parseInt(args[1])) throw new IllegalStateException("Incomplete model set");
        System.out.println("BetterModel parsed " + checked + " blueprints in strict mode, " + bones + " bones.");
    }
}
