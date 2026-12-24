function resume_panel(first,last)
% Paired continuation of E215 campaigns from their last mapping purchase.
here = fileparts(mfilename('fullpath'));
upstream = fullfile(here,'..','p5-cameo-upstream');
addpath(fullfile(here,'direct'),fullfile(here,'direct','generated'), ...
    fullfile(upstream,'shared'),fullfile(upstream,'Graph Cut mex2.0'));
maxNumCompThreads(1);
reg = jsondecode(fileread(fullfile(here,'registration.json')));
out = fullfile(here,'results');
current_family = '';
for panel_id = first:last
    panel = reg.panels(panel_id+1);
    assert(panel.id == panel_id);
    name = sprintf('panel-%02d.json',panel_id);
    destination = fullfile(out,name);
    failed = fullfile(out,sprintf('panel-%02d.failed.json',panel_id));
    assert(~isfile(failed) || isfile(fullfile(here,'registration-amendment.json')));
    if isfile(destination)
        continue
    end
    reference = jsondecode(fileread(fullfile(here,'original',name)));
    if ~strcmp(panel.family,current_family)
        nom = load(fullfile(here,[panel.family '-public.mat']));
        archive = load(fullfile(here,[panel.family '-evaluator.mat']));
        xy = tern2cart(nom.composition);
        coordinates = tern2cart(nom.composition(:,[2 3 1])*100);
        native_graph = form_graph_171116a(nom.composition,coordinates,cameo_author_settings(1));
        assert(max(conncomp(graph(native_graph)))==1,'E218:Disconnected','Disconnected graph.');
        current_family = panel.family;
    end
    xrd = archive.spectra(:,:,panel.world+1);
    values = archive.target(:,panel.world+1);
    n = numel(values);
    start = panel.start(:)';
    initial = numel(start);
    assert(initial==panel.initial_count && isequal(start,sort(unique(start))) && all(start>=1 & start<=n));
    output = struct('id',panel.id,'family',panel.family,'condition',panel.condition,'cluster',panel.cluster, ...
        'world',panel.world,'start',start,'budget',panel.budget,'n',n,'native_graph_edges',nnz(native_graph)/2, ...
        'matlab',version,'mex',mexext,'cameo_seed',panel.cameo_seed);
    assert(isequal(reference.start(:)',start) && reference.native_graph_edges==output.native_graph_edges);
    assert(strcmp(panel.condition,reference.condition) && strcmp(panel.family,reference.family));
    output.ei = reference.ei;
    verify_access(output.ei,values,start,panel.budget);
    paid = [];
    arm = 'cameo';
    try
        rng(panel.cameo_seed,'twister');
        initial_state = rng;
        intact = cameo_offline(upstream,nom.composition,nom.spectral_axis,@measure_both,panel.budget,start,true);
        assert(isequal(intact.paid,paid),'E218:Trace','Native commitments differ from callback.');
        output.cameo = pack_controller(intact,values,initial);
        verify_access(output.cameo,values,start,panel.budget);
        prior = reference.cameo;
        verify_access(prior,values,start,panel.budget);
        pivot = find(prior.property_steps,1);
        reference_count = initial+pivot;
        assert(isequal(reshape(prior.paid(1:reference_count),1,[]),paid(1:reference_count)) && ...
            isequal(output.cameo.property_steps(:), prior.property_steps(:)), ...
            'E218:Prefix','The E215 mapping decisions or switch time differ.');
        first_step = find(output.cameo.property_steps,1);
        assert(~isempty(first_step) && all(output.cameo.property_steps(first_step:end)));
        prefix_count = initial+first_step-1;
        prefix = paid(1:prefix_count);
        output.prefix_count = prefix_count;
        output.first_property_count = prefix_count+1;

        arm = 'reassigned';
        paid = [];
        rng(initial_state);
        paired = paired_loop(cameo_author_settings(sort(start)),nom.composition,nom.spectral_axis(:)', ...
            @measure_both,panel.budget,true,prefix_count);
        assert(isequal(paired.paid,paid) && isequal(paid(1:prefix_count),prefix));
        for step = 1:first_step
            assert(isequaln(intact.trace{step}.state,paired.trace{step}.state), ...
                'E218:DifferentState','Pre-fit history, partition path or RNG diverged before the intervention.');
            if step < first_step
                assert(isequal(intact.trace{step}.partition,paired.trace{step}.partition) && ...
                    intact.trace{step}.query==paired.trace{step}.query);
            end
        end
        output.reassigned = pack_controller(paired,values,initial);
        assert(isequal(output.cameo.property_steps,output.reassigned.property_steps));
        verify_access(output.reassigned,values,start,panel.budget);

        arm = 'prefix_ei';
        paid = [];
        rng(intact.trace{first_step}.state.rng);
        output.prefix_ei = ei_continuation(xy,@measure_property,prefix,panel.budget,'ei',initial);
        assert(isequal(output.prefix_ei.paid,paid) && isequal(paid(1:prefix_count),prefix));
        verify_access(output.prefix_ei,values,start,panel.budget);
    catch failure
        output.failed_arm = arm;
        output.(arm) = struct('paid',paid,'observed',reshape(values(paid),1,[]), ...
            'status','native_stop','failure_id',failure.identifier, ...
            'failure_message',failure.message,'failure_stack',failure.stack);
        write_record(strrep(failed,'.failed.json','.diagnostic.json'),output);
        rethrow(failure)
    end
    write_record(destination,output);
    fprintf('E218_REPORT panel %d prefix %d reference and paired RNG verified\n',panel_id,prefix_count);
end

    function [scans,y] = measure_both(ids)
        ids = ids(:)';
        commit(ids,start);
        scans = xrd(ids,:);
        y = values(ids);
    end

    function y = measure_property(ids)
        ids = ids(:)';
        commit(ids,prefix);
        y = values(ids);
    end

    function commit(ids,expected)
        assert((isempty(paid) && isequal(ids,expected)) || (~isempty(paid) && isscalar(ids)), ...
            'E218:Start','Unexpected prefix or multiple adaptive queries.');
        assert(all(ids==fix(ids) & ids>=1 & ids<=n) && numel(unique(ids))==numel(ids) && ...
            ~any(ismember(ids,paid)) && numel(paid)+numel(ids)<=panel.budget, ...
            'E218:Access','Invalid, duplicate or unbudgeted recipe.');
        paid = [paid ids];
    end
end

function result = pack_controller(path,values,initial)
result = struct('paid',path.paid,'observed',reshape(values(path.paid),1,[]),'status','complete', ...
    'failure_id','','failure_message','','failure_stack',[]);
trace = path.trace;
steps = numel(trace);
assert(steps==numel(path.paid)-initial);
result.property_steps = cellfun(@(x)x.property_mode,trace)';
result.property_region = cellfun(@(x)x.phase_region,trace)';
result.phase_regions = cellfun(@(x)numel(unique(x.partition)),trace)';
result.partitions = path.cluster_path;
result.phase_query = cellfun(@(x)x.phase_query,trace)';
result.switch_statistic = cellfun(@(x)x.switch_statistic,trace)';
result.donors = cell(1,steps);
result.donor_count = zeros(1,steps);
result.rng_before = zeros(steps,625,'uint32');
result.selected_score = NaN(1,steps);
result.property_candidates = cell(1,steps);
result.candidate_scores = cell(1,steps);
for step = 1:steps
    info = trace{step};
    count = initial+step-1;
    assert(isequal(info.state.history,path.paid(1:count)) && info.query==path.paid(count+1));
    assert(isequal(info.partition(:)',result.partitions(step,:)));
    result.rng_before(step,:) = info.state.rng.State(:)';
    recipients = sort(info.state.history);
    donors = recipients;
    if isfield(info,'donors')
        donors = info.donors;
    end
    assert(isequal(sort(donors),recipients));
    result.donors{step} = donors;
    result.donor_count(step) = nnz(donors~=recipients);
    if info.property_mode
        candidates = find(isfinite(info.property_score));
        scores = info.property_score(candidates);
        assert(~isempty(scores) && ~any(ismember(candidates,recipients)));
        [~,winner] = max(scores);
        assert(candidates(winner)==info.query);
        result.property_candidates{step} = candidates(:)';
        result.candidate_scores{step} = scores(:)';
        result.selected_score(step) = scores(winner);
    end
end
end

function verify_access(path,values,start,budget)
ids = path.paid(:);
assert(strcmp(path.status,'complete') && numel(ids)==budget && numel(unique(ids))==budget);
assert(isequal(ids(1:numel(start))',start) && all(ids>=1 & ids<=numel(values)));
assert(all(abs(values(ids)-path.observed(:)) <= 1e-12*(1+abs(values(ids)))));
end

function write_record(destination,data)
temporary = [destination '.tmp'];
handle = fopen(temporary,'w');
assert(handle>=0,'E218:WriteFailure','Unable to open result.');
fprintf(handle,'%s\n',jsonencode(data));
assert(fclose(handle)==0 && movefile(temporary,destination),'E218:WriteFailure','Result write failed.');
end
